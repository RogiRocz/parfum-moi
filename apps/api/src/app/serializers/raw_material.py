from app.models.raw_material import RawMaterial
from app.serializers.commom.base import FIELDS_TO_IGNORE, BaseModelSerializer


class RawMaterialSerializer(BaseModelSerializer):
    class Meta:
        model = RawMaterial
        exclude = FIELDS_TO_IGNORE
        fields = "__all__"
