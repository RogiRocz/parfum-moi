from app.commom.permissions import AppPermission, IsAdminRole, IsPerfumerRole
from app.models.product import Product
from app.serializers.product import ProductSerializer
from app.views.commom.base import BaseModelViewSet


class ProductViewSet(BaseModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    manager_permission = [AppPermission.CAN_MANAGE_PRODUCTS]

    def get_permissions(self):
        if self.action == "list":
            return [(IsAdminRole | IsPerfumerRole)()]
        if self.action in ("create", "update", "partial_update", "destroy"):
            return [IsAdminRole()]
        return super().get_permissions()