from rest_framework import serializers

from app.exceptions.base import BadRequestException
from app.models.commom.choices import PhysicalStateMaterial, PyramidPosition
from app.models.raw_material import RawMaterial
from app.serializers.commom.base import BaseModelSerializer
from app.serializers.commom.convertions import GasToMg, LiquidToMg, SolidToMg


class RawMaterialSerializer(BaseModelSerializer):
    input_value = serializers.DecimalField(
        max_digits=12, decimal_places=4, write_only=True
    )
    input_unit = serializers.CharField(write_only=True)
    lot_factor = serializers.DecimalField(
        max_digits=12, decimal_places=4, write_only=True, required=False
    )
    factor_unit = serializers.CharField(write_only=True, required=False, default="g")

    class Meta:
        model = RawMaterial
        fields = "__all__"
        read_only_fields = (
            "standardized_mass_mg",
            "raw_input_metadata",
            "internal_code",
        )

    def _build_converter(
        self, physical_state, value, unit, density, lot_factor, factor_unit
    ):
        if value < 0:
            raise BadRequestException(
                detail="A quantidade não pode ser menor que zero."
            )

        converter_classes = {
            PhysicalStateMaterial.SOLID: SolidToMg,
            PhysicalStateMaterial.LIQUID: LiquidToMg,
            PhysicalStateMaterial.GAS: GasToMg,
        }

        converter_class = converter_classes.get(physical_state)
        if converter_class and unit not in converter_class.FACTORS_TO_MG:
            raise serializers.ValidationError(
                {
                    "input_unit": f"Unidade '{unit}'' incompatível com o estado físico '{physical_state}'."
                }
            )

        def get_solid_converter():
            return SolidToMg(value, unit)

        def get_liquid_converter():
            if density is None or density < 0:
                raise serializers.ValidationError(
                    {"density": "Obrigatória para matérias-primas líquidas."}
                )
            return LiquidToMg(value, unit, density=density)

        def get_gas_converter():
            if lot_factor is None or lot_factor < 0:
                raise serializers.ValidationError(
                    {"lot_factor": "Obrigatório para matérias-primas gasosas."}
                )
            return GasToMg(value, unit, lot_factor=lot_factor, factor_unit=factor_unit)

        converters_map = {
            PhysicalStateMaterial.SOLID: get_solid_converter,
            PhysicalStateMaterial.LIQUID: get_liquid_converter,
            PhysicalStateMaterial.GAS: get_gas_converter,
        }

        converter_func = converters_map.get(physical_state)

        if not converter_func:
            raise serializers.ValidationError(
                {"physical_state": f"Estado físico não suportado: '{physical_state}'."}
            )

        return converter_func()

    def validate(self, attrs):
        attrs = super().validate(attrs)

        physical_state = attrs.get(
            "physical_state", getattr(self.instance, "physical_state", None)
        )
        density = attrs.get("density", getattr(self.instance, "density", None))

        if "input_value" not in attrs and "input_unit" not in attrs:
            return attrs

        if "input_value" not in attrs or "input_unit" not in attrs:
            raise serializers.ValidationError(
                "Envie 'input_value' e 'input_unit' juntos para recalcular a massa."
            )

        value = attrs.pop("input_value")
        unit = attrs.pop("input_unit")
        lot_factor = attrs.pop("lot_factor", None)
        factor_unit = attrs.pop("factor_unit", "g")

        converter = self._build_converter(
            physical_state, value, unit, density, lot_factor, factor_unit
        )

        try:
            attrs["standardized_mass_mg"] = converter.to_mg()
        except ValueError as exc:
            raise serializers.ValidationError({"input_unit": str(exc)}) from exc

        attrs["raw_input_metadata"] = {
            "input_value": str(value),
            "input_unit": unit,
            "lot_factor": str(lot_factor) if lot_factor is not None else None,
            "factor_unit": factor_unit if lot_factor is not None else None,
        }
        return attrs

    def validate_cas_number(self, value: str):
        digits = value.replace("-", "")

        if not digits or not digits[-1].isdigit():
            raise serializers.ValidationError({"cas_number": "Número CAS inválido."})

        check_digit = int(digits[-1])
        rest = digits[:-1]

        total = sum((len(rest) - i) * int(d) for i, d in enumerate(rest))

        if total % 10 != check_digit:
            raise serializers.ValidationError({"cas_number": "Número CAS inválido."})

        return value

    def validate_pyramid_position(self, value: str):
        if not value:
            raise serializers.ValidationError(
                {"pyramid_position": "Este campo é obrigatório."}
            )

        pyramid_position_mapper = {
            PyramidPosition.TOP: ["top", "topo", "head"],
            PyramidPosition.HEART: [
                "heart",
                "coracao",
                "coração",
                "middle",
                "medio",
                "médio",
            ],
            PyramidPosition.BASE: ["base", "fundo", "bottom"],
        }

        for pos, list in pyramid_position_mapper.items():
            if value.casefold() in list:
                value = pos
                break

        if not value in PyramidPosition:
            raise serializers.ValidationError(
                {"pyramid_position": f"Posição da pirâmide inválida: '{value}'."}
            )

        return value
