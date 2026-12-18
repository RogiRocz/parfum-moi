from django.db import models

from app.models.commom.base_model import BaseModel, ChoicesField, ShortCharField
from app.models.commom.choices import ReasonsSample, SkinReaction, TimeElapsedHours
from app.models.fomula import Formula
from app.models.profiles import TesterProfile


class Sample(BaseModel):
    blind_code = ShortCharField(unique=True)
    formula = models.ForeignKey(Formula, on_delete=models.PROTECT)
    batch_volume_ml = models.PositiveSmallIntegerField()
    is_testing = models.BooleanField(default=True)
    closed_reason = ShortCharField(choices=ReasonsSample, blank=True, null=True)
    closed_at = models.DateTimeField(blank=True, null=True)
    last_evaluation = models.DateField()

    class Meta(BaseModel.Meta):
        verbose_name = "Amostra"
        verbose_name_plural = "Amostras"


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
