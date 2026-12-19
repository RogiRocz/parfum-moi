from typing import Any, ClassVar

from dj_rest_auth.serializers import UserDetailsSerializer
from rest_framework import serializers

from app.models.profiles import AdminProfile, PerfumerProfile, TesterProfile
from app.models.user import BaseUser
from app.serializers.base import BaseModelSerializer


class TesterProfileSerializer(BaseModelSerializer):
    class Meta:
        model = TesterProfile
        fields = ("skin_type", "olfactory_sensitivity", "known_allergies")


class PerfumerProfileSerializer(BaseModelSerializer):
    class Meta:
        model = PerfumerProfile
        fields = ("speciality_family", "crq_license")


class AdminProfileSerializer(BaseModelSerializer):
    class Meta:
        model = AdminProfile
        fields = ("department",)


class CustomUserDetailsSerializer(UserDetailsSerializer):
    PROFILE_MAP: ClassVar[dict[str, tuple[str, type[serializers.ModelSerializer]]]] = {
        BaseUser.UserRole.TESTER: ("tester_profile", TesterProfileSerializer),
        BaseUser.UserRole.PERFUMER: ("perfumer_profile", PerfumerProfileSerializer),
        BaseUser.UserRole.ADMIN: ("admin_profile", AdminProfileSerializer),
    }

    profile = serializers.SerializerMethodField()

    class Meta(UserDetailsSerializer.Meta):
        fields = (*UserDetailsSerializer.Meta.fields, "role", "profile")
        exclude = ("created_at", "updated_at")
        read_only_fields = fields

    def get_profile(self, obj: BaseUser) -> dict[str, Any] | None:
        mapping = self.PROFILE_MAP.get(obj.role)
        if not mapping:
            return None

        attr_name, serializer_cls = mapping
        profile = getattr(obj, attr_name, None)
        return serializer_cls(profile).data if profile else None
