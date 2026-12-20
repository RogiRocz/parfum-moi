from django.contrib import admin
from django.http.response import JsonResponse
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from rest_framework.routers import DefaultRouter

from app.views.formula import FormulaViewSet
from app.views.product import ProductViewSet
from app.views.profiles import (
    AdminProfileViewSet,
    PerfumerProfileViewSet,
    TesterProfileViewSet,
)
from app.views.raw_material import RawMaterialViewSet
from app.views.sample import SampleViewSet
from app.views.supplier import SupplierViewSet


def health(_request):
    """Simple health endpoint, used by the Docker Compose healthcheck."""
    return JsonResponse({"status": "ok"})


router = DefaultRouter()
router.register("suppliers", SupplierViewSet, basename="supplier")
router.register("raw_materials", RawMaterialViewSet, basename="raw-material")
router.register("formulas", FormulaViewSet, basename="formula")
router.register("products", ProductViewSet, basename="product")
router.register("samples", SampleViewSet, basename="sample")
router.register("testers", TesterProfileViewSet, basename="tester")
router.register("perfumers", PerfumerProfileViewSet, basename="perfumer")
router.register("admins", AdminProfileViewSet, basename="admin")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/health/", health, name="health"),
    path("api/auth/", include("dj_rest_auth.urls")),
    path("api/", include(router.urls)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
]
