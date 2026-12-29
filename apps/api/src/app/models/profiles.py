from django.conf import settings
from django.db import models

from app.models.commom.base import BaseModel, ChoicesField, ShortCharField
from app.models.commom.choices import AdminDepartment, OlfactorySensitivity, SkinType


class TesterProfile(BaseModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="tester_profile",
    )

    skin_type = ChoicesField(choices=SkinType.choices)
    olfactory_sensitivity = ChoicesField(choices=OlfactorySensitivity.choices)
    known_allergies = models.JSONField(default=list, blank=True)

    class Meta(BaseModel.Meta):
        verbose_name = "Perfil de Testador"
        verbose_name_plural = "Perfis de Testadores"


class PerfumerProfile(BaseModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="perfumer_profile",
    )

    speciality_family = ShortCharField()
    crq_license = ShortCharField(unique=True)

    class Meta(BaseModel.Meta):
        verbose_name = "Perfil de Perfumista"
        verbose_name_plural = "Perfis de Perfumistas"


class AdminProfile(BaseModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="admin_profile",
    )

    department = ChoicesField(choices=AdminDepartment.choices)

    class Meta(BaseModel.Meta):
        verbose_name = "Perfil de Administrador"
        verbose_name_plural = "Perfis de Administradores"
