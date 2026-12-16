from uuid import uuid7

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

    def __str__(self):
        return str(model_to_dict(self))

class ShortCharField(models.CharField):
    DEFAULT_MAX_LENGTH = 125

    def __init__(self, *args, **kwargs):
        kwargs.setdefault("max_length", self.DEFAULT_MAX_LENGTH)
        super().__init__(*args, **kwargs)

    def deconstruct(self):
        name, path, args, kwargs = super().deconstruct()
        if kwargs.get("max_length") == self.DEFAULT_MAX_LENGTH:
            del kwargs["max_length"]
        return name, path, args, kwargs