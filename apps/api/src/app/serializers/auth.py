from typing import Any, ClassVar

from dj_rest_auth.registration.serializers import RegisterSerializer
from dj_rest_auth.serializers import UserDetailsSerializer
from django.db import transaction
from rest_framework import serializers

from app.models.commom.choices import UserRole
from app.models.profiles import AdminProfile, PerfumerProfile, TesterProfile
from app.models.user import BaseUser
from app.serializers.commom.base import BaseModelSerializer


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


class UserProfileMapping:
    PROFILE_MAP: ClassVar[dict[str, tuple[str, type[serializers.ModelSerializer]]]] = {
        UserRole.TESTER: ("tester_profile", TesterProfileSerializer),
        UserRole.PERFUMER: ("perfumer_profile", PerfumerProfileSerializer),
        UserRole.ADMIN: ("admin_profile", AdminProfileSerializer),
    }


class CustomUserDetailsSerializer(UserDetailsSerializer, UserProfileMapping):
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


from rest_framework import serializers

from app.models.commom.choices import UserRole


class CustomRegisterSerializer(RegisterSerializer, UserProfileMapping):
    role = serializers.ChoiceField(choices=UserRole.choices)
    profile = serializers.DictField(write_only=True, required=True)

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        data = super().validate(data)

        role = data.get("role")
        profile_data = data.get("profile")

        mapping = self.PROFILE_MAP.get(role) if role else None
        if not mapping:
            raise serializers.ValidationError(
                {"role": "Role inválida ou não suportada."}
            )

        _, profile_serializer_cls = mapping
        profile_serializer = profile_serializer_cls(data=profile_data)
        profile_serializer.is_valid(raise_exception=True)

        data["validated_profile"] = profile_serializer.validated_data
        data["profile_serializer_cls"] = profile_serializer_cls
        return data

    def get_cleaned_data(self) -> dict[str, Any]:
        data = super().get_cleaned_data()
        data["role"] = self.validated_data.get("role", "")
        return data

    @transaction.atomic
    def save(self, request: Any) -> BaseUser:
        user: BaseUser = super().save(request)
        user.role = self.validated_data["role"]
        user.save(update_fields=["role"])

        profile_cls = self.validated_data["profile_serializer_cls"]
        profile_model = profile_cls.Meta.model
        profile_model.objects.create(
            user=user,
            **self.validated_data["validated_profile"],
        )
        return user
