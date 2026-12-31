from typing import cast

from app.commom.services import validate_product_eligibility
from app.exceptions.base import (
    FormulaAlreadyPromotedException,
    InvalidStatusTransitionException,
    ValidationException,
)
from app.models.commom.choices import ProductStatus, Status
from app.models.formula import Formula
from app.models.product import Product
from app.models.sample import Sample
from app.serializers.commom.base import BaseModelSerializer


class ProductSerializer(BaseModelSerializer):
    class Meta:
        model = Product
        fields = "__all__"

    def validate_launch_status(self, value):
        ALLOWED_TRANSITIONS: dict[str, set[str]] = {
            ProductStatus.PRE_PRODUCTION: {
                ProductStatus.CATALOG_ACTIVE,
            },
            ProductStatus.CATALOG_ACTIVE: {
                ProductStatus.DISCONTINUED,
            },
            ProductStatus.DISCONTINUED: set(),
        }

        if self.instance is None:
            if value != ProductStatus.PRE_PRODUCTION:
                raise ValidationException(
                    "O status de lançamento deve ser 'Pré-produção' para novos produtos.",
                    log_metadata={"launch_status": value},
                )
            return value

        current_status = (
            self.instance.get("launch_status")
            if isinstance(self.instance, dict)
            else getattr(self.instance, "launch_status", None)
        )

        if value == current_status:
            return value

        allowed = ALLOWED_TRANSITIONS.get(cast(str, current_status), set())
        if value not in allowed:
            raise InvalidStatusTransitionException(
                f"Transição de status inválida de '{current_status}' para '{value}'.",
                log_metadata={"current_status": current_status, "new_status": value},
            )

        return value

    def validate_sku(self, value):
        if value is not None and not value.strip():
            raise ValidationException("O SKU não pode estar vazio.")
        return value

    def validate_commercial_name(self, value):
        if value is not None and not value.strip():
            raise ValidationException("O nome comercial não pode estar vazio.")
        return value

    def validate(self, attrs):
        attrs = super().validate(attrs)

        instance = cast(Product, self.instance)
        formula: Formula | None = attrs.get(
            "approved_formula", getattr(instance, "approved_formula", None)
        )

        if formula is not None and formula.status != Status.IN_TESTING:
            raise InvalidStatusTransitionException(
                "A fórmula precisa estar com o status 'Em Testes' para ser aprovada.",
                log_metadata={"formula_id": getattr(formula, "id", str(formula))},
            )

        if instance is None and formula is not None:
            sample = self.context.get("sample") or (
                Sample.objects.filter(formula=formula).order_by("-created_at").first()
            )
            if sample is not None:
                validate_product_eligibility(sample)

        if Product.objects.filter(formula=formula).exists():
            raise FormulaAlreadyPromotedException(
                "Esta fórmula já foi promovida em outro produto.",
                log_metadata={"formula_id": getattr(formula, "id", str(formula))},
            )

        return attrs
