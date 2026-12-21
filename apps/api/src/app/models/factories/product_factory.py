from factory.declarations import LazyFunction, SubFactory
from factory.django import DjangoModelFactory
from factory.faker import Faker
from factory.fuzzy import FuzzyChoice
from faker import Faker as PyFaker

from app.models.commom.choices import Audience, ProductStatus, VolumeML
from app.models.factories.formula_factory import FormulaFactory
from app.models.factories.user_factory import AdminUserFactory
from app.models.product import Product

fake_fr = PyFaker("fr_FR")
fake = PyFaker()


class ProductFactory(DjangoModelFactory):
    class Meta:
        model = Product

    sku = Faker("ean", length=8)
    commercial_name = LazyFunction(
        lambda: f"{fake_fr.first_name_nonbinary()} {fake.emoji()}"
    )
    approved_formula = SubFactory(FormulaFactory)
    volume_ml = FuzzyChoice(VolumeML.values)
    target_audience = FuzzyChoice(Audience.values)
    launch_status = FuzzyChoice(ProductStatus.values)
    approved_by = SubFactory(AdminUserFactory)
