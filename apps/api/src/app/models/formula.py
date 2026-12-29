from allauth.account.models import UniqueConstraint
from django.conf import settings
from django.db import models
from rest_framework.serializers import ValidationError

from app.models.commom.base import (
    BaseModel,
    ChoicesField,
    DecimalField,
    ShortCharField,
    UUID4Field,
)
from app.models.commom.choices import (
    AttributeIngredient,
    FragranceConcentration,
    Status,
    UserRole,
)
from app.models.raw_material import RawMaterial


class Formula(BaseModel):
    code = UUID4Field()
    working_title = ShortCharField()
    version = models.PositiveSmallIntegerField(default=1)
    creator = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="created_formulas",
        limit_choices_to={"role__in": [UserRole.PERFUMER, UserRole.ADMIN]},
    )
    concentration_type = ChoicesField(choices=FragranceConcentration.choices)
    status = ChoicesField(choices=Status.choices, default=Status.DRAFT)

    class Meta(BaseModel.Meta):
        verbose_name = "Fórmula"
        verbose_name_plural = "Fórmulas"

    def clean(self):
        super().clean()
        if self.creator.pk and self.creator.role not in (
            UserRole.PERFUMER,
            UserRole.ADMIN,
        ):
            raise ValidationError(
                {
                    "creator": "O criador da fórmula deve ser um Perfumista ou Administrador."
                }
            )

    def save(self, *args, **kwargs):
        if not self._state.adding and self.pk:
            previous_status = (
                Formula.objects.filter(pk=self.pk)
                .values_list("status", flat=True)
                .first()
            )
            if previous_status == Status.IN_TESTING and self.status == Status.DRAFT:
                self.version += 1

        super().save(*args, **kwargs)


class FormulaIngredient(BaseModel):
    formula = models.ForeignKey(Formula, on_delete=models.CASCADE)
    raw_material = models.ForeignKey(RawMaterial, on_delete=models.PROTECT)
    percentage = DecimalField(max_digits=5, decimal_places=2)
    attribute = ChoicesField(choices=AttributeIngredient.choices)

    class Meta(BaseModel.Meta):
        verbose_name = "Ingrediente da Fórmula"
        verbose_name_plural = "Ingredientes da Fórmula"
        constraints = [
            UniqueConstraint(
                fields=["formula", "raw_material"],
                name="unique_raw_material_per_formula",
            )
        ]
