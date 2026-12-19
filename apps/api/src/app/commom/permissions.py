from __future__ import annotations

from django.contrib.auth.models import PermissionsMixin
from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView


class HasAppPermission(BasePermission):
    required_permission: str | None = None

    def has_permission(self, request: Request, view: APIView) -> bool:
        user = request.user
        if not user or not user.is_authenticated:
            return False

        codename: str | None = getattr(view, "required_permission", None) or self.required_permission
        if not codename:
            return True

        has_app_perm = getattr(user, "has_app_perm", None)
        if callable(has_app_perm):
            return bool(has_app_perm(codename))

        if isinstance(user, PermissionsMixin):
            return bool(user.has_perm(codename))

        return False

    @classmethod
    def permission_for(cls, codename: str) -> type[BasePermission]:
        class _Permission(HasAppPermission):
            required_permission = codename

        return _Permission