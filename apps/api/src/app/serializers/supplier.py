from app.models.supplier import Supplier
from app.serializers.commom.base import FIELDS_TO_IGNORE, BaseModelSerializer


class SupplySerializer(BaseModelSerializer):
    class Meta:
        model = Supplier
        fields = "__all__"
        exclude = FIELDS_TO_IGNORE
        
