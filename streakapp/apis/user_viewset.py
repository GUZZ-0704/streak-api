from django.db import transaction
from django.utils import timezone
from rest_framework import serializers, viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from streakapp.apis.login_events_viewset import LoginEventSerializer
from streakapp.apis.monthly_score_viewset import MonthlyScoreSerializer
from streakapp.models import User, LoginEvent, SystemTime, MonthlyScore


class UserMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email"]



class UserDetailSerializer(serializers.ModelSerializer):
    login_events = serializers.PrimaryKeyRelatedField(many=True, read_only=True)
    monthly_scores = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    login_events_detalle = LoginEventSerializer(
        source="login_events", many=True, read_only=True
    )
    monthly_scores_detalle = MonthlyScoreSerializer(
        source="monthly_scores", many=True, read_only=True
    )

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "role",
            "current_streak", "last_login_date",
            "login_events", "login_events_detalle",
            "monthly_scores", "monthly_scores_detalle",
        ]
        read_only_fields = fields



class UserPublicSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "role", "current_streak", "last_login_date"]
        read_only_fields = fields

def _time_source() -> timezone.datetime:
    st = SystemTime.objects.first()
    if st and st.is_active and st.simulated_now:
        return st.simulated_now
    return timezone.now()

def _points_for_login(current_streak: int) -> int:
    return 5 if current_streak >= 5 else 1

def _month_key(d):
    return d.year, d.month

class MeViewSet(viewsets.ViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def _prefetched_me(self, request):
        return (
            User.objects.filter(id=request.user.id)
            .prefetch_related("login_events", "monthly_scores")
            .get()
        )

    @action(detail=False, methods=["get"], url_path="summary")
    def summary(self, request):
        me = self._prefetched_me(request)
        return Response(UserDetailSerializer(me).data)

    @transaction.atomic
    @action(detail=False, methods=["post"], url_path="check-in")
    def check_in(self, request):
        user: User = request.user
        now_dt = _time_source()
        today = now_dt.date()
        y, m = _month_key(today)

        monthly, _ = MonthlyScore.objects.get_or_create(
            user=user, year=y, month=m, defaults={"points": 0}
        )

        if user.last_login_date and _month_key(user.last_login_date) != (y, m):
            user.current_streak = 0

        if user.last_login_date == today and LoginEvent.objects.filter(user=user, login_on=today).exists():
            me = self._prefetched_me(request)
            return Response(
                {"detail": "Already checked in today.", "me": UserDetailSerializer(me).data},
                status=status.HTTP_200_OK,
            )

        if user.last_login_date is None:
            user.current_streak = 1
        else:
            delta = (today - user.last_login_date).days
            if delta == 1:
                user.current_streak += 1
            elif delta > 1:
                user.current_streak = 1

        gained = _points_for_login(user.current_streak)
        monthly.points += gained

        LoginEvent.objects.create(user=user, login_on=today)
        user.last_login_date = today
        user.save(update_fields=["current_streak", "last_login_date"])
        monthly.save(update_fields=["points"])

        me = self._prefetched_me(request)
        return Response(
            {
                "gained_points": gained,
                "current_streak": user.current_streak,
                "last_login_date": str(user.last_login_date),
                "me": UserDetailSerializer(me).data,
            },
            status=status.HTTP_200_OK,
        )


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        include = self.request.query_params.get("include", "")
        qs = User.objects.all()
        if "relations" in include or "all" in include:
            qs = qs.prefetch_related("login_events", "monthly_scores")
        return qs

    def get_serializer_class(self):
        include = self.request.query_params.get("include", "")
        if "relations" in include or "all" in include:
            return UserDetailSerializer
        return UserPublicSerializer