from app.commom.permissions import AppPermission
from app.models.supplier import Supplier
from app.serializers.supplier import SupplySerializer
from app.views.commom.base import BaseModelViewSet


class SupplierViewSet(BaseModelViewSet):
    queryset = Supplier.objects.all()
    serializer_class = SupplySerializer
    manager_permission = [AppPermission.CAN_MANAGE_SUPPLY]
