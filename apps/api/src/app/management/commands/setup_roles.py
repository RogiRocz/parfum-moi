from __future__ import annotations

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from django.core.management.base import BaseCommand
from django.db import transaction


class Command(BaseCommand):
    help = (
        "Cria os grupos de perfil e suas permissões customizadas de forma idempotente."
    )

    @transaction.atomic
    def handle(self, *args: object, **options: object) -> None:
        user_model = get_user_model()
        content_type = ContentType.objects.get_for_model(user_model)

        permissions_spec: dict[str, str] = {
            "can_see_catalog": "Pode visualizar o catálogo",
            "can_manage_supply": "Pode gerenciar insumos",
            "can_manage_formulas": "Pode gerenciar fórmulas",
            "can_manage_users": "Pode gerenciar usuários",
            "can_see_samples": "Pode visualizar amostras",
            "can_manage_products": "Pode gerenciar produtos",
        }

        perms: dict[str, Permission] = {}
        for codename, name in permissions_spec.items():
            perm, _ = Permission.objects.get_or_create(
                content_type=content_type,
                codename=codename,
                defaults={"name": name},
            )
            perms[codename] = perm

        groups_permissions: dict[str, list[str]] = {
            "tester": ["can_see_samples"],
            "perfumer": [
                "can_see_catalog",
                "can_manage_formulas",
                "can_manage_supply",
            ],
            "admin": list(permissions_spec.keys()),
        }

        for group_name, codenames in groups_permissions.items():
            group, _ = Group.objects.get_or_create(name=group_name)
            group.permissions.set([perms[code] for code in codenames])

        self.stdout.write(self.style.SUCCESS("Grupos e permissões configurados."))
