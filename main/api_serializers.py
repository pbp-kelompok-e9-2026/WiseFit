from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed

from worth_to_buy_analyzer.roles import is_analyzer

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    role = serializers.SerializerMethodField(help_text="superuser, analyzer, atau user")
    can_open_analyzer = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ["id", "username", "role", "can_open_analyzer"]

    def get_role(self, user) -> str:
        # Sama seperti login web: superuser bebas, akun Analyzer diarahkan ke ruang Analyzer.
        if user.is_superuser:
            return "superuser"
        return "analyzer" if is_analyzer(user) else "user"

    def get_can_open_analyzer(self, user) -> bool:
        return user.is_superuser or is_analyzer(user)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, trim_whitespace=False, style={"input_type": "password"})
    password_confirm = serializers.CharField(write_only=True, trim_whitespace=False, style={"input_type": "password"})

    class Meta:
        model = User
        fields = ["username", "password", "password_confirm"]

    def validate(self, attrs):
        if attrs["password"] != attrs["password_confirm"]:
            raise serializers.ValidationError({"password_confirm": "Konfirmasi password tidak sama."})
        try:  # aturan yang sama dengan UserCreationForm di versi web
            validate_password(attrs["password"], User(username=attrs["username"]))
        except DjangoValidationError as exc:
            raise serializers.ValidationError({"password": list(exc.messages)})
        return attrs

    def create(self, validated_data):
        return User.objects.create_user(username=validated_data["username"], password=validated_data["password"])


class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True, trim_whitespace=False, style={"input_type": "password"})

    def validate(self, attrs):
        user = authenticate(
            request=self.context.get("request"), username=attrs["username"], password=attrs["password"]
        )
        if user is None:
            raise AuthenticationFailed("Username atau password salah.")
        attrs["user"] = user
        return attrs