"""Model profil pengguna."""
from django.contrib.auth.models import User
from django.db import models


USER_ROLES = [
    ('admin', 'Admin'),
    ('dosen', 'Dosen'),
    ('mahasiswa', 'Mahasiswa'),
]


class Profile(models.Model):
    """Profil tambahan untuk menentukan role pengguna LMS."""

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile',
        verbose_name="pengguna",
    )
    role = models.CharField("role", max_length=10, choices=USER_ROLES, default='mahasiswa')
    nim_nip = models.CharField("NIM/NIP", max_length=20, blank=True, default='')
    phone = models.CharField("telepon", max_length=20, blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Profil Pengguna"
        verbose_name_plural = "Profil Pengguna"

    def __str__(self) -> str:
        return f"{self.user.username} ({self.get_role_display()})"
