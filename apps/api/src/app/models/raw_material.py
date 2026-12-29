import uuid

from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

from app.models.commom.base import (
    BaseModel,
    ChoicesField,
    DecimalField,
    ShortCharField,
    UUID4Field,
)
from app.models.commom.choices import (
    ExtractionMethodMaterial,
    OlfactoryFamily,
    OriginMaterial,
    PhysicalStateMaterial,
    PyramidPosition,
)
from app.models.supplier import Supplier


class RawMaterial(BaseModel):
    internal_code = UUID4Field()
    name = ShortCharField()
    cas_number = ShortCharField(db_index=True)
    supplier = models.ForeignKey(Supplier, on_delete=models.PROTECT)
    origin_type = ChoicesField(choices=OriginMaterial.choices)
    extraction_method = ChoicesField(choices=ExtractionMethodMaterial.choices)
    geographical_origin = ShortCharField(blank=True, null=True)
    physical_state = ChoicesField(choices=PhysicalStateMaterial.choices)
    density = DecimalField(decimal_places=4, blank=True, null=True)
    standardized_mass_mg = DecimalField(decimal_places=4)
    raw_input_metadata = models.JSONField(blank=True, verbose_name="raw_data")
    ifra_max_percentage = DecimalField(
        max_digits=5, validators=[MinValueValidator(0.01), MaxValueValidator(100.00)]
    )
    pyramid_position = ChoicesField(choices=PyramidPosition.choices)
    olfactory_family = ChoicesField(choices=OlfactoryFamily.choices)
    notes = models.JSONField(null=True)

    class Meta(BaseModel.Meta):
        verbose_name = "Matéria-prima"
        verbose_name_plural = "Matérias-primas"
