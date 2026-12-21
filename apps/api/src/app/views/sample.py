from app.commom.permissions import AppPermission
from app.models.sample import Sample, SensoryEvaluation
from app.serializers.sample import SampleSerializer, SensoryEvaluationSerializer
from app.views.commom.base import BaseModelViewSet


class SampleViewSet(BaseModelViewSet):
    queryset = Sample.objects.all()
    serializer_class = SampleSerializer
    manager_permission = [
        AppPermission.CAN_SEE_SAMPLES,
    ]


class SensoryEvaluationViewSet(BaseModelViewSet):
    serializer_class = SensoryEvaluationSerializer
    manager_permission = [
        AppPermission.CAN_SEE_SAMPLES,
        AppPermission.CAN_MANAGE_PRODUCTS,
    ]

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
