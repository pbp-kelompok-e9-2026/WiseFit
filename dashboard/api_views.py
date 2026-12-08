from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from django.contrib.auth import logout, authenticate
from django.db.models import Count, Sum
from django.utils import timezone
from .models import Profile, EcoChallenge, EcoChallengeParticipation
from .serializers import (
    ProfileSerializer, ProfileUpdateSerializer,
    DeleteAccountSerializer, EcoChallengeSerializer,
)
from wardrobe.models import ClothingItem

TARGET_WEARS_PER_ITEM = 30

# 1. API BUAT NGELIAT PROFIL & STATISTIK
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def profile_api_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    serializer = ProfileSerializer(profile)
    
    # Logic statistik dari views.py kamu tadi
    from django.db.models import Count, Sum
    TARGET_WEARS_PER_ITEM = 30
    totals = ClothingItem.objects.filter(user=request.user).aggregate(
        item_count=Count('id'),
        total_wears=Sum('wear_count'),
        total_spent=Sum('price'),
    )
    item_count = totals['item_count'] or 0
    wears = totals['total_wears'] or 0
    spent = float(totals['total_spent'] or 0)
    
    score = min(100, round(wears / item_count / TARGET_WEARS_PER_ITEM * 100)) if item_count else 0

    # Gabungin data profile + statistik
    data = serializer.data
    data['stats'] = {
        'wears_logged': wears,
        'avg_cost_per_wear': round(spent / wears) if wears else 0,
        'sustainability_score': score
    }
    return Response(data)


# 2. API BUAT EDIT PROFIL
@api_view(['PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def edit_profile_api_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    serializer = ProfileSerializer(profile, data=request.data, partial=True)
    
    if serializer.is_valid():
        serializer.save()
        return Response({"message": "Profile updated successfully", "data": serializer.data}, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# 3. API BUAT HAPUS AKUN
@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def delete_account_api_view(request):
    serializer = DeleteAccountSerializer(data=request.data)
    
    if serializer.is_valid():
        password = serializer.validated_data['password']
        user = authenticate(username=request.user.username, password=password)
        
        if user is not None:
            logout(request)
            request.user.delete() # Hapus akun
            return Response({"message": "Account deleted successfully"}, status=status.HTTP_204_NO_CONTENT)
            
        return Response({"password": ["Password is incorrect."]}, status=status.HTTP_400_BAD_REQUEST)
        
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def summary_api_view(request):
    """Statistik dashboard: wardrobe + money saved + carbon saved + challenge aktif."""
    totals = ClothingItem.objects.filter(user=request.user).aggregate(
        item_count=Count('id'),
        total_wears=Sum('wear_count'),
        total_spent=Sum('price'),
    )
    item_count = totals['item_count'] or 0
    wears = totals['total_wears'] or 0
    spent = float(totals['total_spent'] or 0)
    avg_cpw = round(spent / wears) if wears else 0
    score = min(100, round(wears / item_count / TARGET_WEARS_PER_ITEM * 100)) if item_count else 0

    # Money saved = (harga jual ulang perkiraan 40%) x item yang dipakai >= TARGET_WEARS_PER_ITEM
    sustainable_items = ClothingItem.objects.filter(user=request.user, wear_count__gte=TARGET_WEARS_PER_ITEM)
    money_saved = sum(float(i.price) * 0.4 for i in sustainable_items)

    # Carbon saved: pakai referensi modul Carbon Footprint kalau ada, fallback estimasi
    CO2_PER_WEAR_KG = 0.5
    carbon_saved = round(
        float(sum(i.wear_count for i in sustainable_items)) * CO2_PER_WEAR_KG, 2
    )
    active_participations = EcoChallengeParticipation.objects.filter(
        user=request.user
    ).exclude(status=EcoChallengeParticipation.Status.LEFT).exclude(
        status=EcoChallengeParticipation.Status.COMPLETED
    ).count()

    completed_participations = EcoChallengeParticipation.objects.filter(
        user=request.user, status=EcoChallengeParticipation.Status.COMPLETED
    ).count()

    return Response({
        'stats': {
            'item_count': item_count,
            'wears_logged': wears,
            'total_spent': round(spent),
            'avg_cost_per_wear': avg_cpw,
            'sustainability_score': score,
            'money_saved': round(money_saved),
            'carbon_saved_kg': round(carbon_saved, 2),
            'active_challenges': active_participations,
            'completed_challenges': completed_participations,
        },
        'profile': ProfileSerializer(
            Profile.objects.get_or_create(user=request.user)[0],
            context={'request': request},
        ).data,
    })


# ---------- PROFILE (versi baru, format error konsisten) ----------
@api_view(['GET', 'PUT', 'PATCH'])
@permission_classes([IsAuthenticated])
def profile_detail_api_view(request):
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'GET':
        return Response(ProfileSerializer(profile, context={'request': request}).data)
    serializer = ProfileUpdateSerializer(
        profile, data=request.data, partial=True, context={'request': request}
    )
    if serializer.is_valid():
        serializer.save()
        return Response({'message': 'Profil diperbarui.', 'data': serializer.data})
    return Response(
        {'success': False, 'code': 'validation_error',
         'message': 'Periksa kembali isian kamu.', 'errors': serializer.errors},
        status=status.HTTP_400_BAD_REQUEST,
    )


# ---------- ECO CHALLENGE ----------
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def challenges_api_view(request):
    if request.method == 'GET':
        qs = EcoChallenge.objects.filter(is_active=True)
        joined = request.query_params.get('joined')
        if joined == '1':
            qs = qs.filter(participations__user=request.user).exclude(
                participations__status=EcoChallengeParticipation.Status.LEFT
            )
        serializer = EcoChallengeSerializer(qs, many=True, context={'request': request})
        return Response(serializer.data)

    # POST = create, admin only
    if not request.user.is_staff:
        return Response(
            {'success': False, 'code': 'forbidden',
             'message': 'Hanya admin yang bisa membuat challenge.'},
            status=status.HTTP_403_FORBIDDEN,
        )
    serializer = EcoChallengeSerializer(data=request.data, context={'request': request})
    if serializer.is_valid():
        serializer.save(created_by=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(
        {'success': False, 'code': 'validation_error',
         'message': 'Periksa kembali isian kamu.', 'errors': serializer.errors},
        status=status.HTTP_400_BAD_REQUEST,
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def join_challenge_api_view(request, challenge_id):
    challenge = EcoChallenge.objects.filter(id=challenge_id, is_active=True).first()
    if not challenge:
        return Response(
            {'success': False, 'code': 'not_found', 'message': 'Challenge tidak ditemukan.'},
            status=status.HTTP_404_NOT_FOUND,
        )
    part, created = EcoChallengeParticipation.objects.get_or_create(
        user=request.user, challenge=challenge,
        defaults={'status': EcoChallengeParticipation.Status.JOINED},
    )
    if not created and part.status == EcoChallengeParticipation.Status.LEFT:
        part.status = EcoChallengeParticipation.Status.JOINED
        part.save(update_fields=['status'])
    serializer = EcoChallengeSerializer(challenge, context={'request': request})
    return Response(serializer.data, status=status.HTTP_200_OK)


@api_view(['PATCH'])
@permission_classes([IsAuthenticated])
def update_progress_api_view(request, challenge_id):
    part = EcoChallengeParticipation.objects.filter(
        user=request.user, challenge_id=challenge_id
    ).first()
    if not part:
        return Response(
            {'success': False, 'code': 'not_found',
             'message': 'Kamu belum mengikuti challenge ini.'},
            status=status.HTTP_404_NOT_FOUND,
        )
    progress = request.data.get('progress')
    if progress is None:
        return Response(
            {'success': False, 'code': 'validation_error',
             'message': 'Field progress wajib.', 'errors': {'progress': ['Wajib diisi.']}},
            status=status.HTTP_400_BAD_REQUEST,
        )
    try:
        progress = int(progress)
        if progress < 0:
            raise ValueError
    except (TypeError, ValueError):
        return Response(
            {'success': False, 'code': 'validation_error',
             'message': 'Progress harus angka >= 0.', 'errors': {'progress': ['Angka >= 0.']}},
            status=status.HTTP_400_BAD_REQUEST,
        )
    part.progress = progress
    if progress >= part.challenge.target:
        part.status = EcoChallengeParticipation.Status.COMPLETED
        part.completed_at = timezone.now()
    else:
        part.status = EcoChallengeParticipation.Status.IN_PROGRESS
    part.save()
    serializer = EcoChallengeSerializer(part.challenge, context={'request': request})
    return Response(serializer.data)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def leave_challenge_api_view(request, challenge_id):
    part = EcoChallengeParticipation.objects.filter(
        user=request.user, challenge_id=challenge_id
    ).first()
    if not part:
        return Response(status=status.HTTP_204_NO_CONTENT)
    part.status = EcoChallengeParticipation.Status.LEFT
    part.save(update_fields=['status'])
    return Response(status=status.HTTP_204_NO_CONTENT)