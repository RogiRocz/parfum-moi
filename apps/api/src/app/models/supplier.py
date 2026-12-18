from django.db import models

from app.models.commom.base_model import BaseModel, ChoicesField, ShortCharField
from app.models.commom.choices import FormatFilesSupplier


class Supplier(BaseModel):
    name = models.CharField(
        max_length=BaseModel.MAX_LENGTH_NAME, unique=True, db_index=True
    )
    country = ShortCharField(db_index=True)
    preferred_format = ChoicesField(choices=FormatFilesSupplier.choices)
    reliability_score = models.DecimalField(max_digits=3, decimal_places=2)

    class Meta(BaseModel.Meta):
        verbose_name = "Fornecedor"
        verbose_name_plural = "Fornecedores"
