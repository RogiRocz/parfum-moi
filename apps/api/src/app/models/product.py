from django.db import models

from app.models.commom.base_model import BaseModel, ChoicesField, ShortCharField
from app.models.commom.choices import Audience, ProductStatus, VolumeML
from app.models.fomula import Formula
from app.models.profiles import AdminProfile


class Product(BaseModel):
    sku = ShortCharField(unique=True)
    commercial_name = ShortCharField(unique=True)
    approved_formula = models.OneToOneField(Formula, on_delete=models.PROTECT)
    volume_ml = ChoicesField(choices=VolumeML.choices)
    target_audience = ChoicesField(choices=Audience.choices)
    launch_status = ChoicesField(choices=ProductStatus.choices)
    approved_by = models.OneToOneField(AdminProfile, on_delete=models.CASCADE)
    approved_at = models.DateTimeField(auto_now_add=True)
