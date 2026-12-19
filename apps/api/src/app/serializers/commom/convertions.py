from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import Decimal
from typing import ClassVar


class BaseUnitConverter(ABC):
    FACTORS_TO_MG: ClassVar[dict[str, Decimal]]

    def __init__(self, value: float | Decimal, unit: str) -> None:
        self.value = Decimal(str(value))
        self.unit = unit.lower()

    @abstractmethod
    def to_mg(self) -> Decimal:
        raise NotImplementedError


class SolidToMg(BaseUnitConverter):
    FACTORS_TO_MG: ClassVar[dict[str, Decimal]] = {
        "mg": Decimal(1),
        "g": Decimal(1000),
        "kg": Decimal(1000000),
    }

    def to_mg(self) -> Decimal:
        factor = self.FACTORS_TO_MG.get(self.unit)
        if factor is None:
            raise ValueError(f"Unidade sólida inválida: '{self.unit}'.")
        return self.value * factor


class LiquidToMg(BaseUnitConverter):
    FACTORS_TO_MG: ClassVar[dict[str, Decimal]] = {
        "ml": Decimal(1000),
        "l": Decimal(1000000),
        "drops": Decimal(20),
    }

    def __init__(
        self,
        value: float | Decimal,
        unit: str,
        density: float | Decimal = 1,
    ) -> None:
        super().__init__(value, unit)
        self.density = Decimal(str(density))

    def to_mg(self) -> Decimal:
        factor = self.FACTORS_TO_MG.get(self.unit)
        if factor is None:
            raise ValueError(f"Unidade líquida inválida: '{self.unit}'.")

        converted: Decimal
        if self.unit.casefold() == "drops":
            converted = (self.value / factor) * self.density
        else:
            converted = self.value * factor * self.density

        return converted * 1000


class GasToMg(BaseUnitConverter):
    FACTORS_TO_MG: ClassVar[dict[str, Decimal]] = {
        # 1. Volume (ex.: fator em g/L, g/m³)
        "l_comprimido": Decimal(1),
        "l": Decimal(1),
        "m3": Decimal(1),
        # 2. Pressão (ex.: fator composto em g/psi, g/bar, g/atm)
        "psi": Decimal(1),
        "bar": Decimal(1),
        "atm": Decimal(1),
        # 3. Molar / Fração (ex.: massa molar em g/mol)
        "mol": Decimal(1),
    }

    MASS_MULTIPLIERS: ClassVar[dict[str, Decimal]] = {
        "mg": Decimal(1),
        "g": Decimal(1000),
        "kg": Decimal(1000000),
    }

    def __init__(
        self,
        value: float | Decimal,
        unit: str,
        lot_factor: float | Decimal,
        factor_unit: str = "g",
    ) -> None:
        super().__init__(value, unit)
        self.lot_factor = Decimal(str(lot_factor))
        self.factor_unit = factor_unit.lower()

    def to_mg(self) -> Decimal:
        unit_factor = self.FACTORS_TO_MG.get(self.unit)
        if unit_factor is None:
            raise ValueError(f"Unidade gasosa inválida: '{self.unit}'.")

        mass_multiplier = self.MASS_MULTIPLIERS.get(self.factor_unit)
        if mass_multiplier is None:
            raise ValueError(f"Unidade do fator inválida: '{self.factor_unit}'.")

        return self.value * unit_factor * self.lot_factor * mass_multiplier
