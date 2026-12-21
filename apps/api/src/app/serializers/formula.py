from app.models.formula import Formula, FormulaIngredient
from app.serializers.commom.base import FIELDS_TO_IGNORE, BaseModelSerializer


class FormulaSerializer(BaseModelSerializer):
    class Meta:
        model = Formula
        fields = '__all__'
        


class FormulaIngredientSerializer(BaseModelSerializer):
    class Meta:
        model = FormulaIngredient
        fields = '__all__'
        
