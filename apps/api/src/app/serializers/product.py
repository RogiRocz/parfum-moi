from app.models.product import Product
from app.serializers.commom.base import FIELDS_TO_IGNORE, BaseModelSerializer


class ProductSerializer(BaseModelSerializer):
    class Meta:
        model = Product
        exclude = FIELDS_TO_IGNORE
        fields = "__all__"
