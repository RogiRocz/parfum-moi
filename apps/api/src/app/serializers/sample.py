from collections import Counter, defaultdict
from datetime import date, timedelta
from typing import cast

from django.db import models
from django.db.models.aggregates import Avg, Count, Sum
from django.db.models.functions.datetime import Now
from rest_framework.serializers import Serializer, SerializerMethodField

from app.exceptions.base import (
    BusinessRuleException,
    ConflictException,
    DuplicateTimeEvaluationException,
    FormulaCannotBeSampleException,
    IrritationAlertException,
    NotFoundException,
    ValidationException,
)
from app.models.commom.choices import ReasonsSample, SkinReaction, Status
from app.models.formula import Formula
from app.models.sample import ExpirationDays, Sample, SensoryEvaluation, expiration
from app.serializers.commom.base import BaseModelSerializer

CLOSED_REASONS = {
    ReasonsSample.CANCELLED,
    ReasonsSample.FORMULA_ARCHIVED,
    ReasonsSample.MANUAL,
    ReasonsSample.REJECTED,
}


class SampleSerializer(BaseModelSerializer):
    class Meta:
        model = Sample
        fields = "__all__"
        read_only_fields = ("blind_code",)

    def validate(self, attrs):
        attrs = super().validate(attrs)

        instance: Sample | None = attrs.get(
            "sample", getattr(self.instance, "sample", None)
        )

        formula: Formula | None = attrs.get(
            "formula", getattr(instance, "formula", None)
        )

        is_testing: bool | None = attrs.get(
            "is_testing", getattr(instance, "is_testing", None)
        )

        blind_code = attrs.get("blind_code", getattr(self.instance, "blind_code", None))
        if (
            blind_code is not None
            and not Sample.objects.filter(blind_code=blind_code).exists()
        ):
            raise NotFoundException(
                code="sample_not_found",
                detail="Código inexistente. Consultar ou avaliar código que não existe.",
                log_metadata={"blind_code": blind_code},
            )

        if is_testing is not None and (is_testing and formula is not None):
            status = formula.status
            if status not in (Status.DRAFT, Status.IN_TESTING):
                raise FormulaCannotBeSampleException(
                    f"A fórmula não pode ser testada. O seu status é {status}"
                )
            formula.status = Status.IN_TESTING
            formula.save()

        return attrs

    def validate_expiration_date(self, value):
        now = date.today()
        if value < now:
            raise ValidationException(
                "A data de validade não pode ser anterior à data atual.",
                log_metadata={"expiration_date": str(value), "current_date": str(now)},
            )

        max_date = now + timedelta(days=ExpirationDays.DAYS_90)
        if value > max_date:
            raise ValidationException(
                f"A data de validade não pode ser superior a {ExpirationDays.DAYS_90} dias.",
                log_metadata={
                    "expiration_date": str(value),
                    "max_days": ExpirationDays.DAYS_90,
                },
            )

        return value

    def clone(self) -> Sample:
        if self.instance is None:
            raise ValidationException("Nenhuma amostra informada para clonagem.")

        original: Sample = self.instance
        overrides = self.validated_data if hasattr(self, "_validated_data") else {}

        formula = overrides.get("formula", original.formula)

        cloned = Sample.objects.create(
            formula=formula,
            batch_volume_ml=overrides.get("batch_volume_ml", original.batch_volume_ml),
            is_testing=True,
            closed_reason=None,
            closed_at=None,
            last_evaluation=None,
            expiration_date=overrides.get("expiration_date", expiration()),
        )

        if formula.status == Status.DRAFT:
            formula.status = Status.IN_TESTING
            formula.save()

        return cloned

    @classmethod
    def closed_by(cls, formula: Formula, reason: str = ReasonsSample.FORMULA_ARCHIVED):
        return Sample.objects.filter(
            formula=formula,
            is_testing=True,
        ).update(
            is_testing=False,
            closed_reason=reason,
            closed_at=Now(),
        )

    def update(self, instance: Sample, validated_data):
        closed_reason = instance.closed_reason

        if closed_reason and any(reason in closed_reason for reason in CLOSED_REASONS):
            raise ConflictException(
                "A amostra está fechada e não pode ser atualizada.",
                log_metadata={
                    "sample_id": str(instance.id),
                    "closed_reason": closed_reason,
                },
            )

        return super().update(instance, validated_data)


class SensoryEvaluationSerializer(BaseModelSerializer):
    class Meta:
        model = SensoryEvaluation
        fields = "__all__"

    def validate(self, attrs):
        attrs = super().validate(attrs)

        instance = cast(SensoryEvaluation, self.instance)
        sample = getattr(instance, "sample", attrs.get("sample"))
        time_evaluation = attrs.get(
            "time_elapsed_hours", getattr(instance, "time_elapsed_hours", None)
        )

        time_evaluations = SensoryEvaluation.objects.filter(sample=sample).values_list(
            "time_elapsed_hours", flat=True
        )

        if time_evaluation in time_evaluations:
            raise DuplicateTimeEvaluationException(
                "Já existe uma avaliação sensorial registrada para este tempo decorrido.",
                log_metadata={
                    "sample_id": str(sample.id),
                    "time_elapsed_hours": time_evaluation,
                },
            )

        if date.today() > sample.expiration_date:
            raise BusinessRuleException(
                "A amostra está vencida e não pode receber novas avaliações sensoriais.",
                log_metadata={
                    "sample_id": str(sample.id),
                    "expiration_date": str(sample.expiration_date),
                },
            )

        num_irritation = SensoryEvaluation.objects.filter(sample=sample).aggregate(
            total=Sum("skin_reaction")
        )["total"]

        if num_irritation and num_irritation >= 2:
            # Aplicar a RN-09 (gatilho de emergência)
            raise IrritationAlertException(
                "Limite de reações cutâneas atingido para esta amostra.",
                log_metadata={
                    "sample_id": str(sample.id),
                    "total_irritations": num_irritation,
                },
            )

        return attrs


class SampleTesterSerializer(BaseModelSerializer):
    class Meta:
        model = Sample
        fields = (
            "blind_code",
            "batch_volume_ml",
            "is_testing",
            "closed_reason",
            "closed_at",
            "last_evaluation",
            "expiration_date",
            "elapsed_hours_windows",
        )
        read_only_fields = fields

    elapsed_hours_windows = SerializerMethodField()

    def get_elapsed_hours_windows(self, obj: Sample) -> list[int]:
        request = self.context.get("request")
        if not request:
            return []

        return list(
            SensoryEvaluation.objects.filter(
                sample=obj,
                tester__user=request.user,
            )
            .values_list("time_elapsed_hours", flat=True)
            .distinct()
        )


class SampleReportSerializer(Serializer):
    total_evaluations = SerializerMethodField()
    averages = SerializerMethodField()
    reactions_count = SerializerMethodField()
    notes_by_skin_type = SerializerMethodField()
    eligibility_product = SerializerMethodField()

    def _get_all_samples(self):
        return Sample.objects.all()

    def get_total_evaluations(self, obj):
        qs = self._get_all_samples()
        return qs.values("sensory_evaluations").annotate(total_evaluations=Count("id"))

    def get_averages(self, obj):
        qs = self._get_all_samples()
        agg = qs.aggregate(projection=Avg("sensory_evaluations__projection_score"))

        return {
            key: round(val, 2) if val is not None else None for key, val in agg.items()
        }

    def get_reactions_count(self, obj):
        qs = self._get_all_samples()
        counts = {choice: 0 for choice in SkinReaction.values}
        rows = (
            qs.filter(sensory_evaluations__isnull=False)
            .values("sensory_evaluations__skin_reaction")
            .annotate(total=Count("sensory_evaluations"))
        )
        for row in rows:
            reaction = row["sensory_evaluations__skin_reaction"]
            counts[reaction] = row["total"]
        return counts

    def get_notes_by_skin_type(self, obj):
        qs = self._get_all_samples()
        notes_by_skin: dict[str, Counter] = defaultdict(Counter)
        rows = qs.filter(sensory_evaluations__isnull=False).values_list(
            "sensory_evaluations__skin_reaction",
            "sensory_evaluations__perceived_notes",
        )
        for skin_reaction, notes in rows:
            skin_key = skin_reaction or "unknown"
            if isinstance(notes, list):
                for note in notes:
                    notes_by_skin[skin_key][str(note)] += 1
            elif isinstance(notes, dict):
                for note, count in notes.items():
                    notes_by_skin[skin_key][str(note)] += (
                        int(count) if isinstance(count, (int, float)) else 1
                    )

        return {
            skin: dict(counter.most_common()) for skin, counter in notes_by_skin.items()
        }

    def get_eligibility_product(self, obj):
        qs = self._get_all_samples()
        samples = (
            qs.annotate(
                eval_count=Count("sensory_evaluations", distinct=True),
                severe_count=Count(
                    "sensory_evaluations",
                    filter=models.Q(
                        sensory_evaluations__skin_reaction=SkinReaction.NONE
                    ),
                    distinct=True,
                ),
            )
            .filter(eval_count__gt=0, severe_count__lt=2)
            .exclude(closed_reason=ReasonsSample.APPROVED)
        )
        return [
            {
                "id": s.pk,
                "blind_code": s.blind_code,
                "total_evaluations": getattr(s, "eval_count", 0),
            }
            for s in samples
        ]
