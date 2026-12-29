from __future__ import annotations

from typing import TYPE_CHECKING, Any
from uuid import uuid4, uuid7

from django.db import models
from django.forms.models import model_to_dict


class BaseModel(models.Model):
    MAX_LENGTH_NAME = 255
    MAX_LENGTH_TITLE = 200
    MAX_LENGTH_SLUG = 255
    MAX_LENGTH_CODE = 50
    MAX_LENGTH_PHONE = 20

    id = models.UUIDField(primary_key=True, default=uuid7, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return str(model_to_dict(self))


class ShortCharField(models.CharField):
    DEFAULT_MAX_LENGTH = 125

    if not TYPE_CHECKING:

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            kwargs.setdefault("max_length", self.DEFAULT_MAX_LENGTH)
            super().__init__(*args, **kwargs)

    def deconstruct(self) -> tuple[str, str, list[Any], dict[str, Any]]:
        name, path, args, kwargs = super().deconstruct()
        if kwargs.get("max_length") == self.DEFAULT_MAX_LENGTH:
            del kwargs["max_length"]
        return name, path, args, kwargs


class ChoicesField(models.CharField):
    DEFAULT_MAX_LENGTH = 20

    if not TYPE_CHECKING:

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            kwargs.setdefault("max_length", self.DEFAULT_MAX_LENGTH)
            kwargs.setdefault("db_index", True)
            super().__init__(*args, **kwargs)

    def deconstruct(self) -> tuple[str, str, list[Any], dict[str, Any]]:
        name, path, args, kwargs = super().deconstruct()
        if kwargs.get("max_length") == self.DEFAULT_MAX_LENGTH:
            del kwargs["max_length"]
        return name, path, args, kwargs


class DecimalField(models.DecimalField):
    DEFAULT_MAX_DIGITS = 10
    DEFAULT_DECIMAL_PLACES = 2

    if not TYPE_CHECKING:

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            kwargs.setdefault("max_digits", self.DEFAULT_MAX_DIGITS)
            kwargs.setdefault("decimal_places", self.DEFAULT_DECIMAL_PLACES)
            super().__init__(*args, **kwargs)

    def deconstruct(self) -> tuple[str, str, list[Any], dict[str, Any]]:
        name, path, args, kwargs = super().deconstruct()
        if kwargs.get("max_digits") == self.DEFAULT_MAX_DIGITS:
            del kwargs["max_digits"]
        if kwargs.get("decimal_places") == self.DEFAULT_DECIMAL_PLACES:
            del kwargs["decimal_places"]
        return name, path, args, kwargs


class UUID4Field(models.UUIDField):
    DEFAULT_PRIMARY_KEY = False
    DEFAULT_UUID_VERSION = staticmethod(uuid4)
    DEFAULT_EDITABLE = False
    DEFAULT_UNIQUE = True

    if not TYPE_CHECKING:

        def __init__(self, *args: Any, **kwargs: Any) -> None:
            kwargs.setdefault("primary_key", self.DEFAULT_PRIMARY_KEY)
            kwargs.setdefault("default", self.DEFAULT_UUID_VERSION)
            kwargs.setdefault("editable", self.DEFAULT_EDITABLE)
            kwargs.setdefault("unique", self.DEFAULT_UNIQUE)
            super().__init__(*args, **kwargs)

    def deconstruct(self) -> tuple[str, str, list[Any], dict[str, Any]]:
        name, path, args, kwargs = super().deconstruct()

        if kwargs.get("primary_key") == self.DEFAULT_PRIMARY_KEY:
            del kwargs["primary_key"]
        if kwargs.get("default") == self.DEFAULT_UUID_VERSION:
            del kwargs["default"]
        if kwargs.get("editable") == self.DEFAULT_EDITABLE:
            del kwargs["editable"]
        if kwargs.get("unique") == self.DEFAULT_UNIQUE:
            del kwargs["unique"]
        return name, path, args, kwargs
