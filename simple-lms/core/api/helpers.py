"""Helper umum REST API: respons, parsing input, validasi upload, dan user."""
import csv
from datetime import datetime
from pathlib import Path

from django.contrib.auth.models import User
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime, parse_time

from rest_framework import status
from rest_framework.response import Response

from ..models import Course, Profile


# Batas upload file.


ALLOWED_UPLOAD_EXTENSIONS = {
    '.pdf', '.doc', '.docx', '.ppt', '.pptx', '.xls', '.xlsx',
    '.txt', '.csv', '.zip', '.rar',
    '.jpg', '.jpeg', '.png', '.gif', '.webp', '.svg',
    '.mp4', '.webm', '.mov', '.mp3', '.wav',
}


MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB


def bad_request(message):
    return Response({'detail': message}, status=status.HTTP_400_BAD_REQUEST)


def forbidden(message='Kamu tidak punya akses ke resource ini.'):
    return Response({'detail': message}, status=status.HTTP_403_FORBIDDEN)


def get_course_or_404(pk):
    return get_object_or_404(
        Course.objects.select_related('teacher', 'teacher__profile'), pk=pk
    )


def parse_date_input(value):
    if not value:
        return None
    try:
        return parse_date(value)
    except (TypeError, ValueError):
        return None


def parse_time_input(value):
    if not value:
        return None
    try:
        return parse_time(value)
    except (TypeError, ValueError):
        return None


def parse_bool_input(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    text = str(value).strip().lower()
    if text in ('1', 'true', 'yes', 'on'):
        return True
    if text in ('0', 'false', 'no', 'off'):
        return False
    return None


def parse_datetime_input(value):
    if not value:
        return None
    parsed = parse_datetime(value)
    if parsed is None:
        try:
            parsed = datetime.fromisoformat(value)
        except (TypeError, ValueError):
            return None
    if timezone.is_naive(parsed):
        parsed = timezone.make_aware(parsed)
    return parsed


def validate_upload(uploaded):
    """Kembalikan pesan error bila file tidak diizinkan, else None."""
    if not uploaded:
        return None
    extension = Path(uploaded.name).suffix.lower()
    if extension not in ALLOWED_UPLOAD_EXTENSIONS:
        return f'Tipe file "{extension or "tanpa ekstensi"}" tidak diizinkan.'
    if uploaded.size > MAX_UPLOAD_SIZE:
        return 'Ukuran file maksimal 10 MB.'
    return None


def get_user_or_404(pk):
    return get_object_or_404(
        User.objects.select_related('profile'), pk=pk
    )


def apply_user_payload(user, data):
    """Terapkan field profil dari request. Kembalikan pesan error atau None."""
    if 'username' in data:
        username = (data.get('username') or '').strip()
        if not username:
            return 'Username wajib diisi.'
        if (
            User.objects.filter(username__iexact=username)
            .exclude(pk=user.pk)
            .exists()
        ):
            return 'Username sudah dipakai.'
        user.username = username
    if 'email' in data:
        user.email = (data.get('email') or '').strip()
    if 'first_name' in data:
        user.first_name = (data.get('first_name') or '').strip()
    if 'last_name' in data:
        user.last_name = (data.get('last_name') or '').strip()
    if 'is_active' in data:
        raw_active = data.get('is_active')
        user.is_active = (
            raw_active
            if isinstance(raw_active, bool)
            else str(raw_active).lower() not in ('false', '0', 'no')
        )
    password = data.get('password')
    if password:
        if len(str(password)) < 6:
            return 'Password minimal 6 karakter.'
        user.set_password(str(password))

    role = data.get('role')
    if role is not None:
        valid_roles = {choice[0] for choice in Profile._meta.get_field('role').choices}
        if role not in valid_roles:
            return 'Role tidak valid.'
    if 'role' in data or 'nim_nip' in data or 'phone' in data:
        profile, _ = Profile.objects.get_or_create(user=user)
        if 'role' in data:
            profile.role = role
        if 'nim_nip' in data:
            profile.nim_nip = (data.get('nim_nip') or '').strip()
        if 'phone' in data:
            profile.phone = (data.get('phone') or '').strip()
        profile.save()
    return None


def csv_response(filename, headers, rows):
    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    writer = csv.writer(response)
    writer.writerow(headers)
    writer.writerows(rows)
    return response
