from app.models.product import Product
from app.serializers.commom.base import FIELDS_TO_IGNORE, BaseModelSerializer


class ProductSerializer(BaseModelSerializer):
    class Meta:
        model = Product
        fields = '__all__'
        
