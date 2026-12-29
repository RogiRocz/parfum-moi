from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response

from app.commom.permissions import AppPermission, IsTesterRole
from app.models.sample import Sample, SensoryEvaluation
from app.serializers.sample import (
    SampleReportSerializer,
    SampleSerializer,
    SampleTesterSerializer,
    SensoryEvaluationSerializer,
)
from app.views.commom.base import BaseModelViewSet


class SampleViewSet(BaseModelViewSet):
    queryset = Sample.objects.all()
    serializer_class = SampleSerializer
    manager_permission = [
        AppPermission.CAN_SEE_SAMPLES,
    ]

    @action(detail=True, methods=["post"], url_path="clone")
    def clone(self, request, pk=None):
        sample = self.get_object()
        serializer = SampleSerializer(
            instance=sample,
            data=request.data,
            partial=True,
            context=self.get_serializer_context(),
        )
        serializer.is_valid(raise_exception=True)
        cloned_sample = serializer.clone()

        output_serializer = self.get_serializer(instance=cloned_sample)
        return Response(output_serializer.data, status=status.HTTP_201_CREATED)

    @action(
        detail=True,
        methods=["get"],
        url_path="tester",
        permission_classes=[IsTesterRole],
    )
    def tester_view(self, request, pk=None):
        sample = self.get_object()
        serializer = SampleTesterSerializer(
            instance=sample,
            context=self.get_serializer_context(),
        )
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"], url_path="report")
    def report(self, request):
        samples = self.filter_queryset(self.get_queryset())
        serializer = SampleReportSerializer(instance=samples)
        return Response(serializer.data, status=status.HTTP_200_OK)


class SensoryEvaluationViewSet(BaseModelViewSet):
    serializer_class = SensoryEvaluationSerializer
    manager_permission = [
        AppPermission.CAN_SEE_SAMPLES,
    ]
    http_method_names = ["get", "post", "head", "options"]

    def get_permissions(self):
        if self.action == "create":
            return [IsTesterRole()]
        return super().get_permissions()

    def get_queryset(self):
        qs = SensoryEvaluation.objects.all()
        sample_pk = self.kwargs.get("sample_pk")
        if sample_pk is not None:
            return qs.filter(sample_id=sample_pk)
        return qs

    def perform_create(self, serializer):
        sample_pk = self.kwargs.get("sample_pk")
        if sample_pk is not None:
            serializer.save(sample_id=sample_pk)
        else:
            serializer.save()
