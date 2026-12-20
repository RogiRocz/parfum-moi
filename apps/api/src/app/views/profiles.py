from app.commom.permissions import AppPermission
from app.models.profiles import AdminProfile, PerfumerProfile, TesterProfile
from app.serializers.auth import (
    AdminProfileSerializer,
    PerfumerProfileSerializer,
    TesterProfileSerializer,
)
from app.views.commom.base import BaseModelViewSet


class BaseProfileViewSet(BaseModelViewSet):
    owner_field = "user"
    manager_permission = [AppPermission.CAN_MANAGE_USERS]
    action_permissions = None


class TesterProfileViewSet(BaseProfileViewSet):
    queryset = TesterProfile.objects.all()
    serializer_class = TesterProfileSerializer


class PerfumerProfileViewSet(BaseProfileViewSet):
    queryset = PerfumerProfile.objects.all()
    serializer_class = PerfumerProfileSerializer


class AdminProfileViewSet(BaseProfileViewSet):
    queryset = AdminProfile.objects.all()
    serializer_class = AdminProfileSerializer
