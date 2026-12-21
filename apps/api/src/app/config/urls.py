from django.contrib import admin
from django.http.response import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter
from rest_framework_nested import routers

from app.views.formula import FormulaIngredientViewSet, FormulaViewSet
from app.views.product import ProductViewSet
from app.views.profiles import (
    AdminProfileViewSet,
    PerfumerProfileViewSet,
    TesterProfileViewSet,
)
from app.views.raw_material import RawMaterialViewSet
from app.views.sample import SampleViewSet, SensoryEvaluationViewSet
from app.views.supplier import SupplierViewSet


def health(_request):
    """Simple health endpoint, used by the Docker Compose healthcheck."""
    return JsonResponse({"status": "ok"})


# Router principal
router = DefaultRouter()
router.register("suppliers", SupplierViewSet, basename="supplier")
router.register("raw_materials", RawMaterialViewSet, basename="raw_material")
router.register("products", ProductViewSet, basename="product")
router.register("testers", TesterProfileViewSet, basename="tester")
router.register("perfumers", PerfumerProfileViewSet, basename="perfumer")
router.register("admins", AdminProfileViewSet, basename="admin")
router.register(r"formulas", FormulaViewSet, basename="formula")
router.register(r"samples", SampleViewSet, basename="sample")
router.register(r"evaluations", SensoryEvaluationViewSet, basename="evaluation")
router.register(r"ingredients", FormulaIngredientViewSet, basename="ingredient")

# Routers aninhados
samples_router = routers.NestedSimpleRouter(router, r"samples", lookup="sample")
samples_router.register(
    r"evaluations",
    SensoryEvaluationViewSet,
    basename="samples_evaluation",
)

formulas_router = routers.NestedSimpleRouter(router, r"formulas", lookup="formula")
formulas_router.register(
    r"ingredients",
    FormulaIngredientViewSet,
    basename="formula_ingredients",
)

api_urlpatterns = [
    path("health/", health, name="health"),
    path("auth/", include("dj_rest_auth.urls")),
    *router.urls,
    *samples_router.urls,
    *formulas_router.urls,
]

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(api_urlpatterns)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
]