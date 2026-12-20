from app.commom.permissions import AppPermission
from app.models.product import Product
from app.serializers.product import ProductSerializer
from app.views.commom.base import BaseModelViewSet


class ProductViewSet(BaseModelViewSet):
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    manager_permission = [AppPermission.CAN_MANAGE_PRODUCTS]
