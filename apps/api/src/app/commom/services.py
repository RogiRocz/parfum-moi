from django.db.models import Avg, Count

from app.exceptions.base import FormulaEligibilityException
from app.models.commom.choices import SkinReaction
from app.models.sample import Sample, SensoryEvaluation

MINIMUM_VALUES_TO_ELIGIBILITY = {
    "NUM_EVALUATIONS": 10,
    "AVG_PLEASANTNESS": 4.0,
    "NUM_IRRITATIONS": 2,
}


def validate_product_eligibility(sample: Sample) -> None:
    evaluations = SensoryEvaluation.objects.filter(sample=sample)

    agg = evaluations.aggregate(
        num_eval=Count("id"),
        avg_pleasantness=Avg("projection_score"),
    )
    num_eval: int = agg["num_eval"] or 0
    avg_pleasantness: float = agg["avg_pleasantness"] or 0.0
    num_irritations: int = evaluations.filter(
        skin_reaction=SkinReaction.IRRITATION
    ).count()

    min_eval = MINIMUM_VALUES_TO_ELIGIBILITY["NUM_EVALUATIONS"]
    min_avg = MINIMUM_VALUES_TO_ELIGIBILITY["AVG_PLEASANTNESS"]
    max_irritations = MINIMUM_VALUES_TO_ELIGIBILITY["NUM_IRRITATIONS"]

    if num_eval < min_eval:
        raise FormulaEligibilityException(
            f"Produto não elegível: número de avaliações atual ({num_eval}) é inferior ao mínimo exigido ({min_eval}).",
            log_metadata={
                "metric": "NUM_EVALUATIONS",
                "current_value": num_eval,
                "minimum_required": min_eval,
            },
        )

    if avg_pleasantness < min_avg:
        raise FormulaEligibilityException(
            f"Produto não elegível: média de agradabilidade atual ({avg_pleasantness:.2f}) é inferior ao mínimo exigido ({min_avg}).",
            log_metadata={
                "metric": "AVG_PLEASANTNESS",
                "current_value": round(avg_pleasantness, 2),
                "minimum_required": min_avg,
            },
        )

    if num_irritations >= max_irritations:
        raise FormulaEligibilityException(
            f"Produto não elegível: número de irritações atual ({num_irritations}) é superior ou igual ao limite permitido ({max_irritations}).",
            log_metadata={
                "metric": "NUM_IRRITATIONS",
                "current_value": num_irritations,
                "minimum_required": max_irritations,
            },
        )
