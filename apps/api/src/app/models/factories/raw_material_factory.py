from factory.declarations import LazyFunction, Maybe, SubFactory
from factory.django import DjangoModelFactory
from factory.faker import Faker
from factory.fuzzy import FuzzyChoice, FuzzyDecimal

from app.models.commom.choices import (
    ExtractionMethodMaterial,
    OlfactoryFamily,
    OriginMaterial,
    PhysicalStateMaterial,
    PyramidPosition,
)
from app.models.factories.supplier_factory import SupplierFactory
from app.models.raw_material import RawMaterial


class RawMaterialFactory(DjangoModelFactory):
    class Meta:
        model = RawMaterial

    internal_code = Faker("bothify", text="RM-#####")
    name = Faker("word")
    cas_number = Faker("bothify", text="##-##-#")
    supplier = SubFactory(SupplierFactory)
    origin_type = FuzzyChoice(OriginMaterial.values)
    extraction_method = FuzzyChoice(ExtractionMethodMaterial.values)
    geographical_origin = Faker("country")
    physical_state = FuzzyChoice(PhysicalStateMaterial.values)
    density = FuzzyDecimal(0.8, 1.2, precision=4)
    standardized_mass_mg = FuzzyDecimal(10.0, 1000.0, precision=4)
    raw_input_metadata = LazyFunction(dict)
    ifra_max_percentage = FuzzyDecimal(0.1, 100.0, precision=2)
    pyramid_position = FuzzyChoice(PyramidPosition.values)
    olfactory_family = FuzzyChoice(OlfactoryFamily.values)
    notes = Maybe(
        decider=Faker("boolean", chance_of_getting_true=70),
        yes_declaration=Faker("sentence", nb_words=10),  # type: ignore[arg-type]
        no_declaration="",  # type: ignore[arg-type]
    )
