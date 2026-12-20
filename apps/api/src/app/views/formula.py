from app.commom.permissions import AppPermission
from app.models.formula import Formula
from app.serializers.formula import FormulaSerializer
from app.views.commom.base import BaseModelViewSet


class FormulaViewSet(BaseModelViewSet):
    queryset = Formula.objects.all()
    serializer_class = FormulaSerializer
    manager_permission = [AppPermission.CAN_MANAGE_FORMULAS]
