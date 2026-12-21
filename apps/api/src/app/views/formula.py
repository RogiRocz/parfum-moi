from app.commom.permissions import AppPermission
from app.models.formula import Formula, FormulaIngredient
from app.serializers.formula import FormulaIngredientSerializer, FormulaSerializer
from app.views.commom.base import BaseModelViewSet


class FormulaViewSet(BaseModelViewSet):
    queryset = Formula.objects.all()
    serializer_class = FormulaSerializer
    manager_permission = [AppPermission.CAN_MANAGE_FORMULAS]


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
