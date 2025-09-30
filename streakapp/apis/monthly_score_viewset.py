from django.utils import timezone
from rest_framework import  viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from streakapp.apis import MonthlyScoreSerializer, MonthlyScoreWithUserSerializer
from streakapp.models import MonthlyScore, User



class MonthlyScoreViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = MonthlyScoreSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user: User = self.request.user
        qs = MonthlyScore.objects.all().select_related("user").order_by("-year", "-month", "-points")
        if getattr(user, "role", "") != "admin":
            qs = qs.filter(user=user)
        return qs

    @action(detail=False, methods=["get"], url_path="ranking")
    def ranking(self, request):
        y = int(request.query_params.get("year", timezone.now().year))
        m = int(request.query_params.get("month", timezone.now().month))
        qs = (
            MonthlyScore.objects
            .filter(year=y, month=m)
            .select_related("user")
            .order_by("-points", "user__id")
        )
        data = MonthlyScoreWithUserSerializer(qs, many=True).data
        return Response(data)