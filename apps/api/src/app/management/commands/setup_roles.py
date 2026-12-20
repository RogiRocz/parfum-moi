from __future__ import annotations

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand
from django.db import transaction

from app.commom.permissions import AppPermission


class Command(BaseCommand):
    help = (
        "Cria os grupos de perfil e suas permissões customizadas de forma idempotente."
    )

    @transaction.atomic
    def handle(self, *args: object, **options: object) -> None:
        user_model = get_user_model()
        content_type = ContentType.objects.get_for_model(user_model)

        perms: dict[str, Permission] = {}
        for codename, name in AppPermission.choices:
            perm, _ = Permission.objects.get_or_create(
                content_type=content_type,
                codename=codename,
                defaults={"name": name},
            )
            perms[codename] = perm

        groups_permissions: dict[str, list[str]] = {
            "tester": [AppPermission.CAN_SEE_SAMPLES],
            "perfumer": [
                AppPermission.CAN_SEE_CATALOG,
                AppPermission.CAN_MANAGE_FORMULAS,
                AppPermission.CAN_MANAGE_SUPPLY,
            ],
            "admin": list(AppPermission.values),
        }

        for group_name, codenames in groups_permissions.items():
            group, _ = Group.objects.get_or_create(name=group_name)
            group.permissions.set([perms[code] for code in codenames])

        self.stdout.write(self.style.SUCCESS("Grupos e permissões configurados."))
