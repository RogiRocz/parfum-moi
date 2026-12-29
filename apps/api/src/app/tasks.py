from django.utils import timezone

from app.models.commom.choices import ReasonsSample
from app.models.sample import Sample


def close_expired_samples() -> int:
    today = timezone.localdate()

    return Sample.objects.filter(
        is_testing=True,
        expiration_data__lt=today,
    ).update(
        is_testing=False,
        closed_at=timezone.now(),
        closed_reason=ReasonsSample.EXPIRED,
    )