"""Aturan jadwal dan status buka/tutup presensi."""
from datetime import datetime

from django.utils import timezone


def attendance_window(session, now=None):
    """Hitung fase presensi berdasarkan jadwal lokal (Asia/Jakarta).

    Fase: 'upcoming' (belum waktunya), 'open' (bisa presensi),
    'closed' (ditutup manual dosen), 'ended' (lewat jam selesai).
    """
    local_now = timezone.localtime(now or timezone.now()).replace(tzinfo=None)
    start_dt = datetime.combine(session.date, session.start_time)
    end_dt = datetime.combine(session.date, session.end_time)
    if local_now < start_dt:
        return 'upcoming'
    if local_now > end_dt:
        return 'ended'
    if session.is_open:
        return 'open'
    return 'closed'


def sync_attendance_session(session, now=None):
    """Auto-tutup sesi yang sudah melewati jam selesai.

    Mengembalikan fase presensi saat ini dan apakah presensi efektif terbuka.
    """
    phase = attendance_window(session, now=now)
    if phase == 'ended' and session.is_open:
        session.is_open = False
        session.save(update_fields=['is_open', 'updated_at'])
    return phase, phase == 'open'
