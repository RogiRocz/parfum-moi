import pytest
from django.core.exceptions import ValidationError

from django.db.models import Field

from app.models.commom.base import BaseModel
from app.models.user import BaseUser

@pytest.fixture
def assert_invalid_choice():
    def _check(factory_class, field_name: str, invalid_value="INVALID_CHOICE"):
        instance = factory_class.build(**{field_name: invalid_value})
        with pytest.raises(ValidationError) as exc:
            instance.full_clean()
        assert field_name in exc.value.message_dict

    return _check

@pytest.fixture
def greater_then_field():
   def _field(field: Field, max_len: int):
       field.