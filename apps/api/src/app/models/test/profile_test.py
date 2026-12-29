import pytest
from django.core.exceptions import ValidationError

from app.models.factories.user_factory import PerfumerUserFactory, UserFactory
from app.models.profiles import AdminProfile, TesterProfile
from app.models.user import BaseUser


@pytest.mark.django_db
class TestBaseUserModel:
    def test_create_user_without_role(self):
        user = UserFactory.build(role="")
        with pytest.raises(ValidationError) as exc:
            user.full_clean()
            assert "role" in exc.value.message_dict

    def test_create_with_invalid_role(self, assert_invalid_choice):
        assert_invalid_choice(BaseUser, "role")

    def test_stringify(self):
        user = UserFactory.build()
        stringify = str(user)
        assert stringify != ""
        print(stringify)

    def test_force_nonexistent_user(self):
        with pytest.raises(ValidationError):
            BaseUser.objects.get(pk="000-000")


class TestTesterProfileModel(TestBaseUserModel):
    def test_with_invalid_skin(self, assert_invalid_choice):
        assert_invalid_choice(TesterProfile, "skin_type")


class TestPerfumerProfileModel(TestBaseUserModel):
    def test_unique_crq(self):
        crq = "CRQ-12345"
        pf1 = PerfumerUserFactory.create(crq_license=crq)
        pf2 = PerfumerUserFactory.build(crq_license=pf1.crq_license)

        with pytest.raises(ValidationError) as exc:
            pf2.full_clean()
        assert "crq_license" in exc.value.message_dict


class TestAdminProfileModel(TestBaseUserModel):
    def test_invalid_department(self, assert_invalid_choice):
        assert_invalid_choice(AdminProfile, "department")
