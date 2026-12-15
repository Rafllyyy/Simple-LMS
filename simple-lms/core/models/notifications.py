"""Model notifikasi in-app."""
from django.contrib.auth.models import User
from django.db import models

from .courses import Course


NOTIFICATION_KINDS = [
    ('announcement', 'Pengumuman'),
    ('content', 'Materi'),
    ('assignment', 'Tugas'),
    ('quiz', 'Kuis'),
    ('grade', 'Nilai'),
    ('forum', 'Forum'),
    ('enrollment', 'Peserta'),
    ('system', 'Sistem'),
]


class Notification(models.Model):
    """Notifikasi in-app untuk satu pengguna."""

    recipient = models.ForeignKey(
        User,
        verbose_name="penerima",
        on_delete=models.CASCADE,
        related_name='notifications',
    )
    actor = models.ForeignKey(
        User,
        verbose_name="pemicu",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='notifications_sent',
    )
    course = models.ForeignKey(
        Course,
        verbose_name="mata kuliah",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='notifications',
    )
    kind = models.CharField(
        "jenis", max_length=20, choices=NOTIFICATION_KINDS, default='system'
    )
    title = models.CharField("judul", max_length=200)
    message = models.TextField("pesan", blank=True, default='')
    url = models.CharField("tautan", max_length=300, blank=True, default='')
    is_read = models.BooleanField("sudah dibaca", default=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        verbose_name = "Notifikasi"
        verbose_name_plural = "Notifikasi"
        ordering = ['-created_at']
        indexes = [
            models.Index(
                fields=['recipient', 'is_read', '-created_at'],
                name='notif_recipient_read_idx',
            ),
        ]

    def __str__(self) -> str:
        return f"{self.recipient.username}: {self.title}"
