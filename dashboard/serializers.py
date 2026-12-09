from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile, EcoChallenge, EcoChallengeParticipation

class ProfileSerializer(serializers.ModelSerializer):
    # Ambil data dari model User bawaan Django
    first_name = serializers.CharField(source='user.first_name', required=False)
    last_name = serializers.CharField(source='user.last_name', required=False)
    email = serializers.EmailField(source='user.email', required=False)
    username = serializers.CharField(source='user.username', read_only=True)

    class Meta:
        model = Profile
        fields = ['username', 'first_name', 'last_name', 'email', 'phone', 'address']

    def update(self, instance, validated_data):
        # Handle update untuk relasi ke model User
        user_data = validated_data.pop('user', {})
        user = instance.user
        
        if 'first_name' in user_data:
            user.first_name = user_data['first_name']
        if 'last_name' in user_data:
            user.last_name = user_data['last_name']
        if 'email' in user_data:
            user.email = user_data['email']
        user.save()
        
        return super().update(instance, validated_data)


class DeleteAccountSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True, style={'input_type': 'password'})

class EcoChallengeSerializer(serializers.ModelSerializer):
    unit_label = serializers.CharField(source='get_unit_display', read_only=True)
    joined = serializers.SerializerMethodField()
    my_progress = serializers.SerializerMethodField()
    my_status = serializers.SerializerMethodField()
    my_status_label = serializers.SerializerMethodField()
    participant_count = serializers.IntegerField(
        source='participations.count', read_only=True
    )

    class Meta:
        model = EcoChallenge
        fields = [
            'id', 'title', 'description', 'target', 'unit', 'unit_label',
            'start_date', 'end_date', 'is_active',
            'joined', 'my_progress', 'my_status', 'my_status_label',
            'participant_count',
        ]

    def _participation(self, obj):
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return None
        # cache per-instance biar tidak query berulang
        cached = getattr(obj, '_my_participation', None)
        if cached is not None:
            return cached
        part = obj.participations.filter(user=request.user).first()
        obj._my_participation = part
        return part

    def get_joined(self, obj):
        return self._participation(obj) is not None

    def get_my_progress(self, obj):
        part = self._participation(obj)
        return part.progress if part else 0

    def get_my_status(self, obj):
        part = self._participation(obj)
        return part.status if part else ''

    def get_my_status_label(self, obj):
        part = self._participation(obj)
        return part.get_status_display() if part else ''


class ProfileUpdateSerializer(ProfileSerializer):

    def validate_email(self, value):
        request = self.context.get('request')
        qs = User.objects.filter(email__iexact=value)
        if request:
            qs = qs.exclude(pk=request.user.pk)
        if qs.exists():
            raise serializers.ValidationError('Email ini sudah dipakai akun lain.')
        return value