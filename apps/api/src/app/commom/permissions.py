from collections.abc import Sequence

from django.contrib.auth.models import PermissionsMixin
from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView


class HasAppPermission(BasePermission):
    required_permission: Sequence[str] = ()

    def has_permission(self, request: Request, view: APIView) -> bool:
        user = request.user
        if not user or not user.is_authenticated:
            return False

        action: str | None = getattr(view, "action", None)
        action_perms: dict[str, Sequence[str]] = getattr(view, "action_permissions", {})

        codenames: Sequence[str] = (
            (action_perms.get(action) if action and action in action_perms else None)
            or getattr(view, "required_permission", None)
            or self.required_permission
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
