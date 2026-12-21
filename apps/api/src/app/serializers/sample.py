from app.models.sample import Sample, SensoryEvaluation
from app.serializers.commom.base import FIELDS_TO_IGNORE, BaseModelSerializer


class SampleSerializer(BaseModelSerializer):
    class Meta:
        model = Sample
        exclude = FIELDS_TO_IGNORE


class SensoryEvaluationSerializer(BaseModelSerializer):
    class Meta:
        model = SensoryEvaluation
        exclude = FIELDS_TO_IGNORE
