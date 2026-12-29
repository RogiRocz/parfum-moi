from collections.abc import Sequence
from typing import TYPE_CHECKING, cast

from django.contrib.auth.models import PermissionsMixin
from django.db import models
from rest_framework.permissions import BasePermission
from rest_framework.request import Request

from app.models.commom.choices import UserRole
from app.models.user import BaseUser

if TYPE_CHECKING:
    from rest_framework.views import APIView


class AppPermission(models.TextChoices):
    CAN_SEE_CATALOG = "can_see_catalog", "Pode visualizar o catálogo"
    CAN_MANAGE_SUPPLY = "can_manage_supply", "Pode gerenciar insumos"
    CAN_MANAGE_FORMULAS = "can_manage_formulas", "Pode gerenciar fórmulas"
    CAN_MANAGE_USERS = "can_manage_users", "Pode gerenciar usuários"
    CAN_SEE_SAMPLES = "can_see_samples", "Pode visualizar amostras"
    CAN_MANAGE_PRODUCTS = "can_manage_products", "Pode gerenciar produtos"


class HasAppPermission(BasePermission):
    required_permission: Sequence[str] = ()

    def has_permission(self, request: Request, view: APIView) -> bool:
        user = request.user
        if not user or not user.is_authenticated:
            return False

        action: str | None = getattr(view, "action", None)
        action_perms: dict[str, Sequence[AppPermission]] = getattr(
            view, "action_permissions", {}
        )
        manager_perms: dict[str, Sequence[AppPermission]] = (
            getattr(view, "action_permissions", None) or {}
        )

        if action and action in action_perms:
            codenames = list(dict.fromkeys([*manager_perms, *action_perms[action]]))
        else:
            codenames = (
                getattr(view, "required_permission", None)
                or self.required_permission
                or manager_perms
            )

        if not codenames:
            return True

        has_app_perm = getattr(user, "has_app_perm", None)
        if callable(has_app_perm):
            return any(bool(has_app_perm(code)) for code in codenames)

        if isinstance(user, PermissionsMixin):
            return any(bool(user.has_perm(code)) for code in codenames)

        return False

    @classmethod
    def permission_for(cls, *codenames: str) -> type[BasePermission]:
        class _Permission(HasAppPermission):
            required_permission = codenames

        return _Permission


class IsAdminRole(BasePermission):
    message = "Apenas administradores podem realizar esta ação."

    def has_permission(self, request, view):
        user = cast(BaseUser, request.user)
        return bool(user and user.is_authenticated and user.role == UserRole.ADMIN)


class IsPerfumerRole(BasePermission):
    message = "Apenas perfumistas podem realizar esta ação."

    def has_permission(self, request, view):
        user = cast(BaseUser, request.user)
        return bool(user and user.is_authenticated and user.role == UserRole.PERFUMER)


class IsTesterRole(BasePermission):
    message = "Apenas testadores podem realizar esta ação."

    def has_permission(self, request, view):
        user = cast(BaseUser, request.user)
        return bool(user and user.is_authenticated and user.role == UserRole.TESTER)
