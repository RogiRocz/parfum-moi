from __future__ import annotations

from typing import Any

from django.contrib.auth.models import (
    AbstractBaseUser,
    Group,
    PermissionsMixin,
)
from django.contrib.auth.models import BaseUserManager as DjangoBaseUserManager
from django.db import models

from app.models.commom.base_model import BaseModel, ShortCharField


class BaseUserManager(DjangoBaseUserManager["BaseUser"]):
    def create_user(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: Any,
    ) -> BaseUser:
        if not email:
            raise ValueError("O campo email é obrigatório.")

        email = self.normalize_email(email)
        extra_fields.setdefault("is_active", True)

        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(
        self,
        email: str,
        password: str | None = None,
        **extra_fields: Any,
    ) -> BaseUser:
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)
        extra_fields.setdefault("role", BaseUser.UserRole.ADMIN)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser precisa ter is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser precisa ter is_superuser=True.")

        return self.create_user(email, password, **extra_fields)


class BaseUser(BaseModel, AbstractBaseUser, PermissionsMixin):
    class UserRole(models.TextChoices):
        ADMIN = "admin", "Admin"
        PERFUMER = "perfumer", "Perfumer"
        TESTER = "tester", "Tester"

    first_name = ShortCharField()
    last_name = ShortCharField()
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=UserRole.choices, blank=True)

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    objects = BaseUserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ("first_name", "last_name")  # type: ignore[assignment]

    class Meta(BaseModel.Meta, AbstractBaseUser.Meta):  # type: ignore[misc]
        abstract = False
        verbose_name = "Usuário"
        verbose_name_plural = "Usuários"

    def save(self, *args, **kwargs):
        is_new = self._state.adding
        super().save(*args, **kwargs)

        if is_new and self.role:
            group, _ = Group.objects.get_or_create(name=self.role)
            self.groups.add(group)

    def has_app_perm(self, codename: str, obj: Any | None = None) -> bool:
        perm = codename if "." in codename else f"{self._meta.app_label}.{codename}"
        return self.has_perm(perm, obj)
