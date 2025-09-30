from rest_framework import serializers, viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from streakapp.apis.user_viewset import UserMiniSerializer
from streakapp.middlewares import IsAdmin
from streakapp.models import SystemTime


class SystemTimeSerializer(serializers.ModelSerializer):
    updated_by = UserMiniSerializer(read_only=True)

    class Meta:
        model = SystemTime
        fields = ["id", "is_active", "simulated_now", "timezone", "updated_by", "updated_at"]
        read_only_fields = ["updated_by", "updated_at"]

class SystemTimeViewSet(viewsets.ModelViewSet):
    queryset = SystemTime.objects.all()
    serializer_class = SystemTimeSerializer

    def get_permissions(self):
        if self.action in {"create", "update", "partial_update", "destroy", "set_now"}:
            return [permissions.IsAuthenticated(), IsAdmin()]
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        serializer.save(updated_by=self.request.user)

    def perform_update(self, serializer):
        serializer.save(updated_by=self.request.user)

    @action(detail=False, methods=["post"], url_path="set-now")
    def set_now(self, request):
        if not IsAdmin().has_permission(request, self):
            raise PermissionDenied("Admin only.")

        payload = request.data
        obj, _ = SystemTime.objects.get_or_create(id=1, defaults={"is_active": False})
        obj.is_active = bool(payload.get("is_active", False))
        obj.simulated_now = payload.get("simulated_now") or None
        obj.timezone = payload.get("timezone", obj.timezone)
        obj.updated_by = request.user
        obj.save()
        return Response(SystemTimeSerializer(obj).data, status=status.HTTP_200_OK)