from factory.declarations import LazyFunction, SubFactory
from factory.django import DjangoModelFactory
from factory.faker import Faker
from factory.fuzzy import FuzzyChoice, FuzzyDecimal

from app.models.commom.choices import (
    AttributeIngredient,
    FragranceConcentration,
    Status,
    UserRole,
)
from app.models.factories.raw_material_factory import RawMaterialFactory
from app.models.factories.user_factory import UserFactory
from app.models.formula import Formula, FormulaIngredient


class FormulaFactory(DjangoModelFactory):
    class Meta:
        model = Formula

    working_title = LazyFunction(
        lambda: f"working in {RawMaterialFactory.build().name}"
    )
    version = 1
    creator = SubFactory(
        UserFactory,
        role=FuzzyChoice([UserRole.PERFUMER, UserRole.ADMIN]),
    )
    concentration_type = FuzzyChoice(FragranceConcentration.values)
    status = FuzzyChoice(Status.values)


class FormulaIngredientFactory(DjangoModelFactory):
    class Meta:
        model = FormulaIngredient

    formula = SubFactory(FormulaFactory)
    raw_material = SubFactory(RawMaterialFactory)
    percentage = FuzzyDecimal(low=1.0, high=99.0)
    attribute = FuzzyChoice(AttributeIngredient.values)
