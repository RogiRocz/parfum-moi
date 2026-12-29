from datetime import timedelta

from django.db import models, transaction
from django.db.models.aggregates import Max
from django.utils import timezone

from app.models.commom.base import BaseModel, ChoicesField, ShortCharField
from app.models.commom.choices import (
    ReasonsSample,
    SkinReaction,
    TimeElapsedHours,
    VolumeML,
)
from app.models.formula import Formula
from app.models.profiles import TesterProfile


class ExpirationDays(models.IntegerChoices):
    DAYS_30 = 30, "30 dias"
    DAYS_60 = 60, "60 dias"
    DAYS_90 = 90, "90 dias"


def expiration():
    return timezone.localdate() + timedelta(days=ExpirationDays.DAYS_30)


class Sample(BaseModel):
    blind_code = ShortCharField(unique=True, blank=True, editable=False)
    formula = models.ForeignKey(Formula, on_delete=models.PROTECT)
    batch_volume_ml = models.PositiveSmallIntegerField(
        choices=VolumeML.choices, default=VolumeML.ML_30
    )
    is_testing = models.BooleanField(default=True)
    closed_reason = ShortCharField(choices=ReasonsSample, blank=True, null=True)
    closed_at = models.DateTimeField(blank=True, null=True)
    last_evaluation = models.DateField(blank=True, null=True)
    expiration_date = models.DateField(
        choices=ExpirationDays.choices, default=expiration, blank=True
    )

    class Meta(BaseModel.Meta):
        verbose_name = "Amostra"
        verbose_name_plural = "Amostras"

    def _generate_blind_code(self) -> str:
        prefix = f"sample {self.formula.pk:03d}-"

        last_code = (
            Sample.objects.select_for_update()
            .filter(blind_code__startswith=prefix)
            .aggregate(max_code=Max("blind_code"))["max_code"]
        )

        if last_code:
            last_seq = int(last_code.split("-")[-1])
            next_seq = last_seq + 1
        else:
            next_seq = 1

        return f"{prefix}{next_seq:02d}"

    def save(self, *args, **kwargs):
        if not self.blind_code:
            with transaction.atomic():
                self.blind_code = self._generate_blind_code()
                return super().save(*args, **kwargs)

        return super().save(*args, **kwargs)


class SensoryEvaluation(BaseModel):
    sample = models.ForeignKey(
        Sample,
        on_delete=models.CASCADE,
        related_name="sensory_evaluations",
    )
    tester = models.ForeignKey(
        TesterProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sensory_evaluations",
    )
    time_elapsed_hours = models.PositiveSmallIntegerField(
        choices=TimeElapsedHours.choices
    )
    perceived_notes = models.JSONField(blank=True, null=True)
    projection_score = models.PositiveSmallIntegerField(
        choices=[(i, str(i)) for i in range(1, 6)]
    )
    skin_reaction = ChoicesField(choices=SkinReaction.choices)
    comments = models.CharField(
        max_length=BaseModel.MAX_LENGTH_NAME, blank=True, null=True
    )

    class Meta(BaseModel.Meta):
        verbose_name = "Avaliação Sensorial"
        verbose_name_plural = "Avaliações Sensoriais"
        constraints = [
            models.UniqueConstraint(
                fields=["sample", "tester", "time_elapsed_hours"],
                name="unique_evaluation_per_sample_tester_time",
            )
        ]