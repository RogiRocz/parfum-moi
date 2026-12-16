from typing import Self

from django.db import models


class BasePaginableQuerySet(models.QuerySet):
    def filter_by(self, **filters) -> Self:
        clean_filters = {k: v for k, v in filters.items() if v is not None and v != ""}
        return self.filter(**clean_filters)

    def order(self, default_ordering: str = "-created_at") -> Self:
        if not self.ordered:
            return self.order_by(default_ordering)
        return self
