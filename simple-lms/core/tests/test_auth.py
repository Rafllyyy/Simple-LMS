"""Test token, autentikasi, ganti password, dan health check."""
from datetime import timedelta

from django.core.cache import cache
from django.utils import timezone
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from .base import BaseAPITestCase


class TokenAndSystemTests(BaseAPITestCase):
    def test_expired_token_is_refreshed_on_login(self):
        cache.clear()
        old_token = Token.objects.create(user=self.mhs)
        Token.objects.filter(pk=old_token.pk).update(
            created=timezone.now() - timedelta(hours=48)
        )

        response = APIClient().post(
            '/api/auth/login/',
            {'username': 'mhs1', 'password': 'secret123'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        new_key = response.data['token']
        self.assertNotEqual(new_key, old_token.key)

        stale = APIClient()
        stale.credentials(HTTP_AUTHORIZATION=f'Token {old_token.key}')
        self.assertEqual(stale.get('/api/me/').status_code, 401)

        fresh = APIClient()
        fresh.credentials(HTTP_AUTHORIZATION=f'Token {new_key}')
        self.assertEqual(fresh.get('/api/me/').status_code, 200)

    def test_health_endpoint_is_public(self):
        response = APIClient().get('/api/health/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'ok')

    def test_health_alias_is_public(self):
        response = APIClient().get('/health/')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['status'], 'ok')

    def test_change_password_rejects_wrong_old_password(self):
        response = self.client_for(self.mhs).post(
            '/api/auth/change-password/',
            {'old_password': 'salah', 'new_password': 'baru12345'},
            format='json',
        )
        self.assertEqual(response.status_code, 400)

    def test_change_password_returns_new_token(self):
        client = self.client_for(self.mhs)
        old_key = Token.objects.get(user=self.mhs).key
        response = client.post(
            '/api/auth/change-password/',
            {'old_password': 'secret123', 'new_password': 'baru12345'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertNotEqual(response.data['token'], old_key)
        self.mhs.refresh_from_db()
        self.assertTrue(self.mhs.check_password('baru12345'))
