from django.conf import settings
from django.db import models


class Profile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    address = models.CharField(max_length=255, blank=True)

    def __str__(self):
        return f"Profile of {self.user.username}"

class EcoChallenge(models.Model):
    class Unit(models.TextChoices):
        WEARS = 'wears', 'Kali pakai'
        ITEMS = 'items', 'Item'
        DAYS = 'days', 'Hari'
        KG_CO2E = 'kg_co2e', 'kg CO2e'

    title = models.CharField(max_length=120)
    description = models.TextField(blank=True)
    target = models.PositiveIntegerField(help_text='Angka target, mis. 30')
    unit = models.CharField(max_length=16, choices=Unit.choices, default=Unit.WEARS)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_challenges',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-start_date', '-id']

    def __str__(self):
        return self.title


class EcoChallengeParticipation(models.Model):
    class Status(models.TextChoices):
        JOINED = 'joined', 'Diikuti'
        IN_PROGRESS = 'in_progress', 'Sedang berjalan'
        COMPLETED = 'completed', 'Selesai'
        LEFT = 'left', 'Keluar'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='challenge_participations',
    )
    challenge = models.ForeignKey(
        EcoChallenge,
        on_delete=models.CASCADE,
        related_name='participations',
    )
    progress = models.PositiveIntegerField(default=0)
    status = models.CharField(
        max_length=16, choices=Status.choices, default=Status.JOINED
    )
    joined_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('user', 'challenge')
        ordering = ['-joined_at']

    def __str__(self):
        return f'{self.user.username} → {self.challenge.title}'