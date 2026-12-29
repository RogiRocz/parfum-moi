from factory.declarations import PostGenerationMethodCall, SubFactory
from factory.django import DjangoModelFactory
from factory.faker import Faker
from factory.fuzzy import FuzzyChoice

from app.models.commom.choices import (
    AdminDepartment,
    OlfactorySensitivity,
    SkinType,
    UserRole,
)
from app.models.profiles import AdminProfile, PerfumerProfile, TesterProfile

from .. import BaseUser

PERFUMERY_ALLERGIES = [
    "Linalool",
    "Limonene",
    "Geraniol",
    "Coumarin",
    "Citronellol",
    "Cinnamal",
    "Eugenol",
    "Citral",
    "Oakmoss",
    "Benzyl Salicylate",
]


class UserFactory(DjangoModelFactory):
    class Meta:
        model = BaseUser

    first_name = Faker("first_name")
    last_name = Faker("last_name")
    email = Faker("email")
    role = FuzzyChoice(UserRole.values)
    is_active = Faker('boolean', chance_of_getting_true=100)
    is_staff = Faker('boolean', chance_of_getting_true=0)
    password = PostGenerationMethodCall("set_password", "password123")


class TesterUserFactory(DjangoModelFactory):
    class Meta:
        model = TesterProfile

    user = SubFactory(UserFactory, role=UserRole.TESTER)
    skin_type = FuzzyChoice(SkinType.values)
    olfactory_sensitivity = FuzzyChoice(OlfactorySensitivity.values)
    known_allergies = Faker(
        "random_elements",
        elements=PERFUMERY_ALLERGIES,
        length=3,
        unique=True,
    )


class PerfumerUserFactory(DjangoModelFactory):
    class Meta:
        model = PerfumerProfile

    user = SubFactory(UserFactory, role=UserRole.PERFUMER)
    speciality_family = Faker("word")
    crq_license = Faker("bothify", text="CRQ-#####")


class AdminUserFactory(DjangoModelFactory):
    class Meta:
        model = AdminProfile

    user = SubFactory(UserFactory, role=UserRole.ADMIN)
    department = FuzzyChoice(AdminDepartment.values)
