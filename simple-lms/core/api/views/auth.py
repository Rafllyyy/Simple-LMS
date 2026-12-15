"""Endpoint autentikasi: login, logout, dan ganti password."""
from datetime import timedelta

from django.conf import settings
from django.contrib.auth import authenticate
from django.utils import timezone

from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes, throttle_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from ...models import Profile
from ...throttles import LoginRateThrottle
from ..helpers import bad_request, forbidden
from ..serializers.users import user_to_dict


@api_view(['POST'])
@permission_classes([AllowAny])
@throttle_classes([LoginRateThrottle])
def login(request):
    username = (request.data.get('username') or '').strip()
    password = request.data.get('password') or ''
    if not username or not password:
        return bad_request('Username dan password wajib diisi.')

    user = authenticate(request, username=username, password=password)
    if user is None:
        return Response(
            {'detail': 'Username atau password salah.'},
            status=status.HTTP_401_UNAUTHORIZED,
        )
    if not user.is_active:
        return forbidden('Akun ini dinonaktifkan.')

    Profile.objects.get_or_create(user=user)
    token, created = Token.objects.get_or_create(user=user)
    ttl_hours = getattr(settings, 'TOKEN_TTL_HOURS', 0)
    if (
        not created
        and ttl_hours
        and token.created < timezone.now() - timedelta(hours=ttl_hours)
    ):
        token.delete()
        token = Token.objects.create(user=user)
    return Response({'token': token.key, 'user': user_to_dict(user)})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout(request):
    Token.objects.filter(user=request.user).delete()
    return Response({'detail': 'Berhasil logout.'})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def change_password(request):
    old_password = request.data.get('old_password') or ''
    new_password = request.data.get('new_password') or ''
    if not request.user.check_password(old_password):
        return bad_request('Password lama salah.')
    if len(new_password) < 6:
        return bad_request('Password baru minimal 6 karakter.')
    request.user.set_password(new_password)
    request.user.save()
    Token.objects.filter(user=request.user).delete()
    token = Token.objects.create(user=request.user)
    return Response({'detail': 'Password berhasil diubah.', 'token': token.key})
