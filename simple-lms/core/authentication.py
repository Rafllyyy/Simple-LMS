"""Autentikasi token dengan masa berlaku."""
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from rest_framework.authentication import TokenAuthentication
from rest_framework.exceptions import AuthenticationFailed


class ExpiringTokenAuthentication(TokenAuthentication):
    """TokenAuthentication yang menolak token lebih tua dari TOKEN_TTL_HOURS."""

    def authenticate_credentials(self, key):
        user, token = super().authenticate_credentials(key)
        ttl_hours = getattr(settings, 'TOKEN_TTL_HOURS', 0)
        if ttl_hours and token.created < timezone.now() - timedelta(hours=ttl_hours):
            token.delete()
            raise AuthenticationFailed(
                'Sesi sudah kedaluwarsa. Silakan login kembali.'
            )
        return user, token
