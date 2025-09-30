from django.urls import include, path
from rest_framework import routers

from streakapp.apis import MeViewSet, UserViewSet, LoginEventViewSet, MonthlyScoreViewSet, SystemTimeViewSet
from streakapp.apis.register_viewset import RegisterViewSet

router = routers.DefaultRouter()
router.register(r"me", MeViewSet, basename="me")
router.register(r"users", UserViewSet, basename="users")
router.register(r"login-events", LoginEventViewSet, basename="login-events")
router.register(r"monthly-scores", MonthlyScoreViewSet, basename="monthly-scores")
router.register(r"system-time", SystemTimeViewSet, basename="system-time")
router.register(r"register", RegisterViewSet, basename="register")

urlpatterns = [

    path('', include(router.urls)),
]