from rest_framework import viewsets, permissions

from streakapp.apis.serializers import LoginEventSerializer
from streakapp.models import LoginEvent, User



class LoginEventViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LoginEventSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user: User = self.request.user
        qs = LoginEvent.objects.all().select_related("user").order_by("-login_on", "-id")
        if getattr(user, "role", "") != "admin":
            qs = qs.filter(user=user)
        return qs