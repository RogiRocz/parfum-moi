from typing import Any, ClassVar

from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from app.logging.mixins import SerializerLoggingMixin
from app.models.commom.base import BaseModel


class BaseSerializerLoggingMixin(serializers.BaseSerializer, SerializerLoggingMixin):
    sensitive_fields: ClassVar[frozenset[str]] = frozenset(
        {"password", "password_confirm", "token", "access", "refresh", "secret"}
    )

    def _sanitize(self, payload: Any) -> Any:
        if isinstance(payload, dict):
            return {
                k: "[protected]"
                if k.lower() in self.sensitive_fields
                else self._sanitize(v)
                for k, v in payload.items()
            }
        if isinstance(payload, list):
            return [self._sanitize(item) for item in payload]
        return payload

    def to_internal_value(self, data: Any) -> Any:
        self.log.debug(
            "serializer_parse_started",
            metadata={"fields": list(data.keys()) if isinstance(data, dict) else []},
        )
        try:
            internal = super().to_internal_value(data)
        except ValidationError as exc:
            self.log.warning(
                "serializer_parse_failed",
                error_code="parsed_validation_error",
                metadata={"errors": self._sanitize(exc.detail)},
            )
            raise

        self.log.debug(
            "serializer_parse_succeeded",
            metadata={
                "validated_fields": list(internal.keys())
                if isinstance(internal, dict)
                else []
            },
        )
        return internal

    def to_representation(self, instance: Any) -> dict[str, Any]:
        self.log.debug(
            "serializer_encode_started",
            metadata={"instance_type": instance.__class__.__name__},
        )
        representation = super().to_representation(instance)
        self.log.debug(
            "serializer_encode_succeeded",
            metadata={"encoded_fields": list(representation.keys())},
        )
        return representation


FIELDS_TO_IGNORE = BaseModel._meta.get_field('id')


class BaseSerializer(BaseSerializerLoggingMixin, serializers.Serializer):
    pass


class BaseModelSerializer(BaseSerializerLoggingMixin, serializers.ModelSerializer):
    pass
