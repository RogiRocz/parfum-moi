from app.models.formula import Formula, FormulaIngredient
from app.serializers.commom.base import FIELDS_TO_IGNORE, BaseModelSerializer


class FormulaSerializer(BaseModelSerializer):
    class Meta:
        model = Formula
        exclude = FIELDS_TO_IGNORE
        fields = "__all__"


class FormulaIngredientSerializer(BaseModelSerializer):
    class Meta:
        model = FormulaIngredient
        exclude = FIELDS_TO_IGNORE
        fields = "__all__"
