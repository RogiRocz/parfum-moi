from app.commom.permissions import AppPermission
from app.models.sample import Sample
from app.serializers.sample import SampleSerializer
from app.views.commom.base import BaseModelViewSet


class SampleViewSet(BaseModelViewSet):
    queryset = Sample.objects.all()
    serializer_class = SampleSerializer
    manager_permission = [
        AppPermission.CAN_SEE_SAMPLES,
    ]
