from django.db import models

from app.models.commom.base_model import (
    BaseModel,
    ChoicesField,
    DecimalField,
    ShortCharField,
)
from app.models.commom.choices import (
    AttributeIngredient,
    FragranceConcentration,
    Status,
)
from app.models.profiles import PerfumerProfile
from app.models.raw_material import RawMaterial


class Formula(BaseModel):
    code = ShortCharField(unique=True)
    working_title = ShortCharField()
    version = models.PositiveSmallIntegerField(default=1)
    creator = models.OneToOneField(PerfumerProfile, on_delete=models.PROTECT)
    concentration_type = ChoicesField(choices=FragranceConcentration.choices)
    status = ChoicesField(choices=Status.choices)

    class Meta(BaseModel.Meta):
        verbose_name = "Fórmula"
        verbose_name_plural = "Fórmulas"


class FormulaIngredient(BaseModel):
    formula = models.ForeignKey(Formula, on_delete=models.CASCADE)
    raw_material = models.ForeignKey(RawMaterial, on_delete=models.PROTECT)
    percentage = DecimalField(max_digits=5, decimal_places=2)
    attribute = ChoicesField(choices=AttributeIngredient.choices)

    class Meta(BaseModel.Meta):
        verbose_name = "Ingrediente da Fórmula"
        verbose_name_plural = "Ingredientes da Fórmula"
