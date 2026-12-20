from app.commom.permissions import AppPermission
from app.models.raw_material import RawMaterial
from app.serializers.raw_material import RawMaterialSerializer
from app.views.commom.base import BaseModelViewSet


class RawMaterialViewSet(BaseModelViewSet):
    queryset = RawMaterial.objects.all()
    serializer_class = RawMaterialSerializer
    manager_permission = [AppPermission.CAN_SEE_CATALOG]
