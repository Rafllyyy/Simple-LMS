"""Throttle khusus endpoint login."""
from rest_framework.throttling import AnonRateThrottle


class LoginRateThrottle(AnonRateThrottle):
    """Batasi percobaan login dari satu alamat IP."""

    scope = 'login'
