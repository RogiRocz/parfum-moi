from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from app.commom.permissions import AppPermission, IsAdminRole
from app.models.formula import Formula, FormulaIngredient
from app.serializers.formula import (
    FormulaIngredientSerializer,
    FormulaSerializer,
    ensure_formula_unlocked,
)
from app.views.commom.base import BaseModelViewSet


class FormulaViewSet(BaseModelViewSet):
    queryset = Formula.objects.all()
    serializer_class = FormulaSerializer
    manager_permission = [AppPermission.CAN_MANAGE_FORMULAS]

    def perform_create(self, serializer) -> None:
        serializer.save(creator=self.request.user)
        return super().perform_create(serializer)

    @action(
        detail=True,
        methods=["post"],
        url_path="archive",
        permission_classes=[IsAdminRole],
    )
    def archive(self, request):
        formula = self.get_object()
        reason = request.data.get("reason")

        serializer = FormulaSerializer(
            instance=formula,
            context=self.get_serializer_context(),
        )
        archived_formula = serializer.archived(reason=reason)

        output_serializer = FormulaSerializer(
            instance=archived_formula,
            context=self.get_serializer_context(),
        )
        return Response(output_serializer.data, status=status.HTTP_200_OK)


class FormulaIngredientViewSet(BaseModelViewSet):
    serializer_class = FormulaIngredientSerializer
    manager_permission = [
        AppPermission.CAN_MANAGE_FORMULAS,
        AppPermission.CAN_SEE_SAMPLES,
        AppPermission.CAN_MANAGE_PRODUCTS,
    ]

    def get_queryset(self):
        qs = FormulaIngredient.objects.all()
        formula_pk = self.kwargs.get("formula_pk")
        if formula_pk is not None:
            return qs.filter(formula_id=formula_pk)
        return qs

    def perform_create(self, serializer):
        formula_pk = self.kwargs.get("formula_pk")
        if formula_pk is not None:
            serializer.save(formula_id=formula_pk)
        else:
            serializer.save()

    def perform_destroy(self, instance):
        ensure_formula_unlocked(instance.formula)
        super().perform_destroy(instance)
