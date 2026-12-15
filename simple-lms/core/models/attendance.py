"""Model sesi presensi dan record kehadiran mahasiswa."""
from datetime import time

from django.contrib.auth.models import User
from django.db import models

from .courses import Course, CourseMember


ATTENDANCE_STATUSES = [
    ('present', 'Hadir'),
    ('permitted', 'Izin'),
    ('sick', 'Sakit'),
    ('absent', 'Alfa'),
]


class AttendanceSession(models.Model):
    """Satu pertemuan/perkuliahan untuk mencatat kehadiran mahasiswa."""

    course = models.ForeignKey(
        Course,
        verbose_name="matkul",
        on_delete=models.CASCADE,
        related_name='attendance_sessions',
    )
    title = models.CharField("topik/pertemuan", max_length=200)
    date = models.DateField("tanggal")
    start_time = models.TimeField("jam mulai", default=time(8, 0))
    end_time = models.TimeField("jam selesai", default=time(9, 40))
    is_open = models.BooleanField("presensi dibuka", default=True)
    created_by = models.ForeignKey(
        User,
        verbose_name="dibuat oleh",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='attendance_sessions_created',
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Sesi Presensi"
        verbose_name_plural = "Sesi Presensi"
        ordering = ['-date', '-id']

    def __str__(self) -> str:
        return f"[{self.course.name}] {self.title} ({self.date})"


class AttendanceRecord(models.Model):
    """Status kehadiran satu mahasiswa pada satu sesi presensi."""

    session = models.ForeignKey(
        AttendanceSession,
        verbose_name="sesi",
        on_delete=models.CASCADE,
        related_name='records',
    )
    member = models.ForeignKey(
        CourseMember,
        verbose_name="mahasiswa",
        on_delete=models.CASCADE,
        related_name='attendance_records',
    )
    status = models.CharField(
        "status", max_length=10, choices=ATTENDANCE_STATUSES, default='absent'
    )
    note = models.CharField("catatan", max_length=200, blank=True, default='')
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Presensi Mahasiswa"
        verbose_name_plural = "Presensi Mahasiswa"
        unique_together = [['session', 'member']]
        ordering = ['member__user_id__username']

    def __str__(self) -> str:
        return (
            f"{self.session.title} - "
            f"{self.member.user_id.username}: {self.get_status_display()}"
        )
