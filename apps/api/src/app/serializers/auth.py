from typing import Any, ClassVar

from dj_rest_auth.registration.serializers import RegisterSerializer
from dj_rest_auth.serializers import LoginSerializer, UserDetailsSerializer
from django.db import transaction
from rest_framework import serializers

from app.models.commom.base import BaseModel
from app.models.commom.choices import UserRole
from app.models.profiles import AdminProfile, PerfumerProfile, TesterProfile
from app.models.user import BaseUser
from app.serializers.commom.base import BaseModelSerializer


class UserSerializer(BaseModelSerializer):
    class Meta:
        model = BaseUser
        fields = (
            *tuple(
                f.name
                for f in BaseUser._meta.concrete_fields
                if f.name
                not in (
                    "password",
                    "is_superuser",
                    "is_staff",
                    "last_login",
                )
            ),
        )
        read_only_fields = fields


class TesterProfileSerializer(BaseModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = TesterProfile
        fields = ("user", "skin_type", "olfactory_sensitivity", "known_allergies")


class PerfumerProfileSerializer(BaseModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = PerfumerProfile
        fields = ("user", "speciality_family", "crq_license")


class AdminProfileSerializer(BaseModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = AdminProfile
        fields = (
            "user",
            "department",
        )


class UserProfileMapping:
    PROFILE_MAP: ClassVar[dict[str, tuple[str, type[serializers.ModelSerializer]]]] = {
        UserRole.TESTER: ("tester_profile", TesterProfileSerializer),
        UserRole.PERFUMER: ("perfumer_profile", PerfumerProfileSerializer),
        UserRole.ADMIN: ("admin_profile", AdminProfileSerializer),
    }

    def get_profile_serializer_class(
        self, role: str
    ) -> type[serializers.ModelSerializer] | None:
        mapping = self.PROFILE_MAP.get(role)
        return mapping[1] if mapping else None

    def get_profile_entry(
        self, obj: BaseUser
    ) -> tuple[Any | None, type[serializers.ModelSerializer]] | None:
        mapping = self.PROFILE_MAP.get(obj.role)
        if not mapping:
            return None

        attr_name, serializer_cls = mapping
        profile_instance = getattr(obj, attr_name, None)
        return profile_instance, serializer_cls


class CustomUserDetailsSerializer(UserDetailsSerializer, UserProfileMapping):
    profile = serializers.SerializerMethodField()

    class Meta(UserDetailsSerializer.Meta):
        fields = (
            *tuple(
                f.name
                for f in BaseUser._meta.concrete_fields
                if f.name
                not in (
                    "password",
                    "is_superuser",
                    "is_staff",
                    "last_login",
                )
            ),
            "profile",
        )
        read_only_fields = tuple(f.name for f in BaseModel._meta.get_fields())

    def get_profile(self, obj: BaseUser) -> dict[str, Any] | None:
        entry = self.get_profile_entry(obj)
        if not entry or entry[0] is None:
            return None

        profile_instance, serializer_cls = entry
        data = dict(serializer_cls(profile_instance).data)
        data.pop("user", None)
        return data

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        attrs = super().validate(attrs)

        raw_profile = (
            self.initial_data.get("profile")
            if isinstance(self.initial_data, dict)
            else None
        )
        if raw_profile is None or self.instance is None:
            return attrs

        user: BaseUser = self.instance
        entry = self.get_profile_entry(user)
        if not entry:
            raise serializers.ValidationError({"role": "Role inválida ou sem perfil."})

        profile_instance, profile_serializer_cls = entry
        profile_serializer = profile_serializer_cls(
            instance=profile_instance,
            data=raw_profile,
            partial=self.partial,
        )
        profile_serializer.is_valid(raise_exception=True)

        attrs["profile"] = profile_serializer.validated_data
        return attrs

    @transaction.atomic
    def update(self, instance: BaseUser, validated_data: dict[str, Any]) -> BaseUser:
        profile_data = validated_data.pop("profile", None)

        instance = super().update(instance, validated_data)

        if profile_data is not None:
            profile_serializer_cls = self.get_profile_serializer_class(instance.role)
            if profile_serializer_cls:
                profile_model = profile_serializer_cls.Meta.model
                profile_model.objects.update_or_create(
                    user=instance,
                    defaults=profile_data,
                )

        return instance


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


class CustomLoginSerializer(LoginSerializer):
    username = None
