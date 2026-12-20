from collections.abc import Sequence
from typing import ClassVar

from rest_framework import viewsets

from app.commom.permissions import AppPermission
from app.models.user import BaseUser


class BaseModelViewSet(viewsets.ModelViewSet):
    owner_field: str | None = None
    manager_permission: ClassVar[Sequence[AppPermission] | None] = None
    action_permissions: ClassVar[dict[str, Sequence[AppPermission]] | None] = {}

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user

        if not isinstance(user, BaseUser):
            return qs.none()

        if user.is_superuser or (
            self.manager_permission
            and any(user.has_app_perm(perm) for perm in self.manager_permission)
        ):
            return qs

        if self.owner_field:
            return qs.filter(**{self.owner_field: user})

        return qs
