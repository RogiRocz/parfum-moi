from collections.abc import Sequence

from django.db.models.query import QuerySet
from rest_framework.pagination import PageNumberPagination
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from app.models.commom.queryset_pagination import BasePaginableQuerySet


class DefaultMetaPagination(PageNumberPagination):
    page_size = 10
    page_size_query_param = "items_per_page"
    max_page_size = 100

    def paginate_queryset(
        self,
        queryset: QuerySet | Sequence,
        request: Request,
        view: APIView | None = None,
    ) -> list | None:
        if isinstance(queryset, BasePaginableQuerySet):
            queryset = queryset.order()
        elif isinstance(queryset, QuerySet) and not queryset.ordered:
            queryset = queryset.order_by("-created_at")

        return super().paginate_queryset(queryset, request, view)

    def get_paginated_response(self, data):
        assert self.page is not None
        assert self.request is not None

        return Response(
            {
                "meta": {
                    "total_items": self.page.paginator.count,
                    "total_pages": self.page.paginator.num_pages,
                    "items_per_page": self.get_page_size(self.request),
                    "page": self.page.number,
                    "has_next": self.page.has_next(),
                    "has_previous": self.page.has_previous(),
                },
                "results": data,
            }
        )

    def get_schema_operation_parameters(self, view):
        parameters = super().get_schema_operation_parameters(view)

        for param in parameters:
            if param["name"] == self.page_query_param:
                param["schema"]["default"] = 1
            elif param["name"] == self.page_size_query_param:
                param["schema"]["default"] = self.page_size

        return parameters

    def get_paginated_response_schema(self, schema):
        return {
            "type": "object",
            "required": ["meta", "results"],
            "properties": {
                "meta": {
                    "type": "object",
                    "required": [
                        "total_items",
                        "total_pages",
                        "items_per_page",
                        "page",
                        "has_next",
                        "has_previous",
                    ],
                    "properties": {
                        "total_items": {
                            "type": "integer",
                            "example": 42,
                            "description": "Total de registros encontrados.",
                        },
                        "total_pages": {
                            "type": "integer",
                            "example": 3,
                            "description": "Total de páginas disponíveis.",
                        },
                        "items_per_page": {
                            "type": "integer",
                            "example": 10,
                            "description": "Quantidade de itens retornados por página.",
                        },
                        "page": {
                            "type": "integer",
                            "example": 1,
                            "description": "Página atual.",
                        },
                        "has_next": {
                            "type": "boolean",
                            "example": True,
                            "description": "Indica se existe uma próxima página.",
                        },
                        "has_previous": {
                            "type": "boolean",
                            "example": False,
                            "description": "Indica se existe uma página anterior.",
                        },
                    },
                },
                "results": schema,
            },
        }
