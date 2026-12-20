from app.models.sample import Sample
from app.serializers.commom.base import FIELDS_TO_IGNORE, BaseModelSerializer


class SampleSerializer(BaseModelSerializer):
    class Meta:
        model = Sample
        exclude = FIELDS_TO_IGNORE
        fields = "__all__"
