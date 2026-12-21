from factory.django import DjangoModelFactory
from factory.faker import Faker
from factory.fuzzy import FuzzyChoice, FuzzyDecimal

from app.models.commom.choices import FormatFilesSupplier
from app.models.supplier import Supplier


class SupplierFactory(DjangoModelFactory):
    class Meta:
        model = Supplier

    name = Faker("company")
    country = Faker("country")
    preferred_format = FuzzyChoice(FormatFilesSupplier.values)
    reliability_score = FuzzyDecimal(low=0.0, high=9.99)
