from rest_framework.permissions import AllowAny
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework.response import Response

from rest_framework import serializers

from streakapp.apis import UserPublicSerializer
from streakapp.models import User


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    password2 = serializers.CharField(write_only=True, trim_whitespace=False, required=False)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "password2"]
        extra_kwargs = {"username": {"required": True}, "email": {"required": True}}

    def validate_email(self, value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email is already in use.")
        return value

    def validate(self, attrs):
        pwd = attrs.get("password")
        pwd2 = attrs.pop("password2", None)
        if pwd2 is not None and pwd != pwd2:
            raise serializers.ValidationError({"password2": "Passwords do not match."})
        try:
            validate_password(pwd)
        except ValidationError as e:
            raise serializers.ValidationError({"password": list(e.messages)})
        return attrs

    def create(self, validated_data):
        user = User(
            username=validated_data["username"],
            email=validated_data["email"],
            role=getattr(User, "Role", None).USER if hasattr(User, "Role") else "user",
        )
        user.set_password(validated_data["password"])
        user.save()
        return user


from rest_framework import mixins, serializers, status, viewsets


class RegisterViewSet(mixins.CreateModelMixin, viewsets.GenericViewSet):
    serializer_class = RegisterSerializer
    permission_classes = [AllowAny]
    queryset = User.objects.all()

    def create(self, request, *args, **kwargs):
        resp = super().create(request, *args, **kwargs)
        user = User.objects.get(pk=resp.data["id"])
        return Response(UserPublicSerializer(user).data, status=status.HTTP_201_CREATED)
