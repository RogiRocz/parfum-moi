from datetime import datetime, time, timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone
from django_q.models import Schedule


class Command(BaseCommand):
    help = "Registra ou atualiza os agendamentos do django_q no banco de dados."

    def handle(self, *args, **options):
        tomorrow = timezone.localdate() + timedelta(days=1)
        next_midnight = timezone.make_aware(datetime.combine(tomorrow, time.min))

        schedule, created = Schedule.objects.update_or_create(
            name="Close Expired Samples Daily",
            defaults={
                "func": "app.tasks.close_expired_samples",
                "schedule_type": Schedule.DAILY,
                "repeats": -1,
                "next_run": next_midnight,
            },
        )

        action = "criado" if created else "atualizado"
        self.stdout.write(
            self.style.SUCCESS(
                f"Agendamento '{schedule.name}' {action} com sucesso "
                f"(próxima execução: {schedule.next_run})."
            )
        )
