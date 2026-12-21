from __future__ import annotations

from django.core.management import call_command
from django.core.management.base import BaseCommand

from app.models.user import BaseUser


class Command(BaseCommand):
    help = (
        "Primeira utilização da API: configura os grupos/permissões (setup_roles) "
        "e popula o banco com o seed, se ele ainda estiver vazio."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Roda o seed mesmo se já houver dados (limpando os atuais, exceto superusuários).",
        )

    def handle(self, *args: object, **options: object) -> None:
        # 1. Roles: idempotente, pode rodar sempre
        call_command("setup_roles")

        # 2. Seed: só na primeira utilização (banco sem usuários), salvo --force
        if BaseUser.objects.exists() and not options["force"]:
            self.stdout.write(
                "Banco já populado — seed ignorado. "
                "Use --force para repopular do zero."
            )
            return

        call_command("seed", clear=bool(options["force"]))
        self.stdout.write(self.style.SUCCESS("Bootstrap concluído."))
