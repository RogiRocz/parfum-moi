from app.models.sample import Sample, SensoryEvaluation
from app.serializers.commom.base import FIELDS_TO_IGNORE, BaseModelSerializer


class SampleSerializer(BaseModelSerializer):
    class Meta:
        model = Sample
        fields = '__all__'


class SensoryEvaluationSerializer(BaseModelSerializer):
    class Meta:
        model = SensoryEvaluation
        fields = '__all__'
