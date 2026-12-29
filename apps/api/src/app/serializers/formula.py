from collections import defaultdict
from decimal import ROUND_HALF_UP, Decimal
from typing import cast

from django.db.models.aggregates import Sum
from rest_framework import serializers

from app.exceptions.base import (
    ConcentrationMismatchException,
    ConflictException,
    FormulaIngredientPercentageException,
    FormulaLockedException,
    IncompleteFormulaPercentageException,
    ValidationException,
)
from app.models.commom.choices import (
    AttributeIngredient,
    FragranceConcentration,
    ReasonsSample,
    Status,
    UserRole,
)
from app.models.formula import Formula, FormulaIngredient
from app.models.user import BaseUser
from app.serializers.commom.base import BaseModelSerializer
from app.serializers.sample import SampleSerializer

CONCENTRATION_RANGES: dict[str, tuple[Decimal, Decimal]] = {
    FragranceConcentration.PARFUM: (Decimal("20.00"), Decimal("30.00")),
    FragranceConcentration.EDP: (Decimal("15.00"), Decimal("20.00")),
    FragranceConcentration.EDT: (Decimal("5.00"), Decimal("15.00")),
    FragranceConcentration.COLONIA: (Decimal("2.00"), Decimal("5.00")),
}

LOCKED_STATUSES = {
    Status.IN_TESTING,
    Status.APPROVED,
    Status.ARCHIVED,
}


def ensure_formula_unlocked(formula: Formula | None) -> None:
    if formula is not None and formula.status in LOCKED_STATUSES:
        raise FormulaLockedException(
            log_metadata={
                "formula_id": str(formula.pk),
                "status": formula.status,
            }
        )


def validate_percentage(percentage: Decimal | None, raw_material=None) -> None:
    if percentage is None or not (Decimal(0) < percentage <= Decimal(100)):
        raise FormulaIngredientPercentageException(
            detail=(
                f"A porcentagem do ingrediente ({percentage}%) para a matéria-prima "
                f"'{raw_material}' é inválida. Deve ser maior que 0 e menor ou igual a 100."
            ),
            log_metadata={
                "percentage": str(percentage),
                "raw_material_id": str(getattr(raw_material, "pk", None)),
            },
        )


def get_formula_total_percentage(
    formula: Formula | None, exclude_instance=None
) -> Decimal:
    qs = FormulaIngredient.objects.filter(formula=formula)
    if exclude_instance is not None:
        qs = qs.exclude(pk=exclude_instance.pk)
    return qs.aggregate(total=Sum("percentage"))["total"] or Decimal("0.00")


class FormulaSerializer(BaseModelSerializer):
    class Meta:
        model = Formula
        fields = "__all__"
        read_only_fields = ("code", "version", "concentration_type")

    creator = serializers.PrimaryKeyRelatedField(
        queryset=BaseUser.objects.filter(role__in=[UserRole.PERFUMER, UserRole.ADMIN]),
        error_messages={
            "does_not_exist": (
                "Usuário não encontrado ou sem permissão para criar fórmulas "
                "(apenas Perfumista ou Administrador)."
            ),
        },
    )

    dominant_family = serializers.SerializerMethodField()
    olfactory_pyramid = serializers.SerializerMethodField()

    def validate(self, attrs):
        attrs = super().validate(attrs)

        new_status = attrs.get("status", getattr(self.instance, "status", None))
        concentration_type = attrs.get(
            "concentration_type",
            getattr(self.instance, "concentration_type", None),
        )

        if self.instance is not None:
            changing_header_fields = set(attrs.keys()) - {"status"}
            if self.instance.status in LOCKED_STATUSES and changing_header_fields:
                ensure_formula_unlocked(self.instance)

        if self.instance is not None and new_status != Status.DRAFT:
            conc_range = CONCENTRATION_RANGES.get(concentration_type)
            if conc_range is not None:
                min_pct, max_pct = conc_range
                total_active = FormulaIngredient.objects.filter(
                    formula=self.instance,
                    attribute=AttributeIngredient.ACTIVE_SCENT,
                ).aggregate(total=Sum("percentage"))["total"] or Decimal("0.00")

                if not (min_pct < total_active < max_pct):
                    raise ConcentrationMismatchException(
                        {
                            "concentration_type": (
                                f"A soma dos ingredientes com ativação olfativa "
                                f"({total_active}%) deve estar entre {min_pct}% e "
                                f"{max_pct}% para {concentration_type}."
                            )
                        },
                        log_metadata={
                            "formula_id": str(self.instance.pk),
                            "concentration_type": concentration_type,
                            "total_active": str(total_active),
                            "min_pct": str(min_pct),
                            "max_pct": str(max_pct),
                        },
                    )

        return attrs

    def _get_scent_profile(self, obj: Formula) -> dict:
        cache = getattr(self, "_profile_cache", {})
        if obj.pk not in cache:
            cache[obj.pk] = calculate_active_scent_profile(obj)
            self._profile_cache = cache
        return cache[obj.pk]

    def get_dominant_family(self, obj: Formula) -> str | None:
        return self._get_scent_profile(obj)["dominant_family"]

    def get_olfactory_pyramid(self, obj: Formula) -> dict[str, str]:
        return self._get_scent_profile(obj)["pyramid"]

    def archived(self, reason: str | None = None):
        instance = cast(Formula, self.instance)
        if instance is None:
            raise ValidationException("Nenhuma fórmula informada para arqivar.")

        if instance.status != Status.IN_TESTING:
            raise ConflictException(
                "Não é possível arquivar uma fórmula que não esta sendo testada.",
                log_metadata={
                    "formula_id": str(instance.pk),
                    "status": instance.status,
                },
            )

        instance.status = Status.ARCHIVED
        instance.save()
        resolved_reason = reason or ReasonsSample.FORMULA_ARCHIVED

        SampleSerializer.closed_by(
            formula=instance,
            reason=resolved_reason,
        )

        return instance


def calculate_active_scent_profile(formula: Formula) -> dict:
    ingredients = FormulaIngredient.objects.filter(
        formula=formula,
        attribute=AttributeIngredient.ACTIVE_SCENT,
    ).select_related("raw_material")

    total_active = Decimal("0.00")
    by_position: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))
    by_family: dict[str, Decimal] = defaultdict(lambda: Decimal("0.00"))

    for item in ingredients:
        pct = item.percentage or Decimal("0.00")
        total_active += pct

        position = str(item.raw_material.pyramid_position)
        family = str(item.raw_material.olfactory_family)

        by_position[position] += pct
        by_family[family] += pct

    if total_active == Decimal("0.00"):
        return {
            "total_active_percentage": Decimal("0.00"),
            "pyramid": {},
            "dominant_family": None,
        }

    pyramid: dict[str, Decimal] = {}
    for pos, pos_sum in by_position.items():
        pyramid[pos] = ((pos_sum / total_active) * Decimal(100)).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )

    diff = Decimal("100.00") - sum(pyramid.values(), Decimal("0.00"))
    if diff != Decimal("0.00") and pyramid:
        largest_pos = max(pyramid, key=lambda p: (pyramid[p], p))
        pyramid[largest_pos] += diff

    dominant_family = min(
        by_family.keys(),
        key=lambda fam: (-by_family[fam], fam),
    )

    return {
        "total_active_percentage": total_active.quantize(Decimal("0.01")),
        "pyramid": {pos: str(val) for pos, val in pyramid.items()},
        "dominant_family": dominant_family,
    }


class FormulaIngredientSerializer(BaseModelSerializer):
    class Meta:
        model = FormulaIngredient
        fields = "__all__"

    def validate(self, attrs):
        attrs = super().validate(attrs)

        instance: FormulaIngredient | None = self.instance

        formula: Formula | None = attrs.get(
            "formula", getattr(instance, "formula", None)
        )
        raw_material = attrs.get(
            "raw_material", getattr(instance, "raw_material", None)
        )
        percentage: Decimal | None = attrs.get(
            "percentage", getattr(instance, "percentage", None)
        )
        new_status: Status | None = attrs.get(
            "status", getattr(instance, "status", None)
        )

        ensure_formula_unlocked(formula)
        if instance is not None and instance.formula != formula:
            ensure_formula_unlocked(instance.formula)

        if new_status != Status.DRAFT:
            current_total = get_formula_total_percentage(formula)
            if current_total != Decimal(100):
                raise IncompleteFormulaPercentageException(
                    detail=(
                        f"A porcentagem total da fórmula é {current_total}%. "
                        f"O total deve ser exatamente 100%."
                    ),
                    log_metadata={
                        "formula_id": str(getattr(formula, "pk", None)),
                        "current_total": str(current_total),
                    },
                )

        validate_percentage(percentage, raw_material)

        if formula is not None and raw_material is not None and percentage is not None:
            qs = FormulaIngredient.objects.filter(formula=formula)
            if instance is not None:
                qs = qs.exclude(pk=instance.pk)

            if qs.filter(raw_material=raw_material).exists():
                raise serializers.ValidationError(
                    {
                        "raw_material": (
                            f"A matéria-prima '{raw_material}' já está presente nesta fórmula."
                        )
                    }
                )

            if formula.status == Status.DRAFT:
                current_total = get_formula_total_percentage(formula)
                new_total = current_total + percentage
                if new_total > Decimal("100.00"):
                    raise FormulaIngredientPercentageException(
                        detail=(
                            f"A soma das porcentagens na fórmula em rascunho ({new_total}%) "
                            f"não pode ultrapassar 100.00%."
                        ),
                        log_metadata={
                            "formula_id": str(formula.pk),
                            "current_total": str(current_total),
                            "attempted_percentage": str(percentage),
                            "new_total": str(new_total),
                        },
                    )

        return attrs
