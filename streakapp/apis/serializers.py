from django.contrib.auth import get_user_model
from rest_framework import serializers
from streakapp.models import LoginEvent, MonthlyScore, User


class UserMiniSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email"]


class LoginEventSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoginEvent
        fields = ["id", "login_on", "created_at"]

class MonthlyScoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = MonthlyScore
        fields = ["id", "year", "month", "points"]

class MonthlyScoreWithUserSerializer(serializers.ModelSerializer):
    user_id = serializers.PrimaryKeyRelatedField(source="user", read_only=True)
    user_detail = UserMiniSerializer(source="user", read_only=True)

    class Meta:
        model = MonthlyScore
        fields = ["id", "year", "month", "points", "user_id", "user_detail"]
