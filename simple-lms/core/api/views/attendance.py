"""Endpoint presensi perkuliahan."""
from collections import defaultdict

from django.db import transaction
from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ...models import (
    ATTENDANCE_STATUSES,
    AttendanceRecord,
    AttendanceSession,
    CourseMember,
)
from ..helpers import (
    bad_request,
    forbidden,
    get_course_or_404,
    parse_bool_input,
    parse_date_input,
    parse_time_input,
)
from ..serializers.attendance import (
    attendance_session_to_dict,
    attendance_student_summary,
)
from ..services.attendance import (
    attendance_window,
    sync_attendance_session,
)
from ..services.permissions import can_manage_course, course_access


def _attendance_payload(session, request, access, detail=False):
    return attendance_session_to_dict(
        session,
        access=access,
        user=request.user,
        detail=detail,
    )


def _attendance_collection(course, access, user):
    """Ambil sesi, anggota, dan record presensi satu mata kuliah."""
    sessions = list(
        course.attendance_sessions.select_related(
            'created_by', 'course__teacher'
        ).all()
    )
    members = list(
        course.coursemember.select_related(
            'user_id', 'user_id__profile'
        ).order_by('user_id__username')
    )
    records = list(
        AttendanceRecord.objects.filter(session__course=course).select_related(
            'member__user_id', 'member__user_id__profile'
        )
    )
    by_session = defaultdict(list)
    for record in records:
        by_session[record.session_id].append(record)
    payload = {
        'sessions': [
            attendance_session_to_dict(
                session,
                access=access,
                user=user,
                records=by_session[session.id],
                members=members,
            )
            for session in sessions
        ],
    }
    if access == 'mahasiswa':
        payload['summary'] = attendance_student_summary(
            sessions, members, by_session, user
        )
    return sessions, members, by_session, payload


def _parse_session_times(data, existing=None, require=False):
    """Parse start_time/end_time; kembalikan (start, end, error_response)."""
    start = existing.start_time if existing else None
    end = existing.end_time if existing else None

    if require or 'start_time' in data:
        raw_start = data.get('start_time')
        parsed = parse_time_input(raw_start) if raw_start not in (None, '') else None
        if not parsed:
            return None, None, bad_request(
                'Jam mulai wajib diisi dengan format HH:MM.'
            )
        start = parsed

    if require or 'end_time' in data:
        raw_end = data.get('end_time')
        parsed = parse_time_input(raw_end) if raw_end not in (None, '') else None
        if not parsed:
            return None, None, bad_request(
                'Jam selesai wajib diisi dengan format HH:MM.'
            )
        end = parsed

    if start is None or end is None or start >= end:
        return None, None, bad_request(
            'Jam selesai harus lebih besar dari jam mulai.'
        )
    return start, end, None


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def course_attendance(request, pk):
    course = get_course_or_404(pk)
    access = course_access(request.user, course)
    if not access:
        return forbidden()

    if request.method == 'GET':
        _, _, _, payload = _attendance_collection(course, access, request.user)
        return Response(payload)

    if not can_manage_course(request.user, course):
        return forbidden('Hanya dosen pengampu yang bisa membuat sesi presensi.')
    title = (request.data.get('title') or '').strip()
    date_value = (request.data.get('date') or '').strip()
    date = parse_date_input(date_value)
    if not title or not date:
        return bad_request('Topik dan tanggal wajib diisi dengan format YYYY-MM-DD.')
    start_time, end_time, time_error = _parse_session_times(
        request.data, require=True
    )
    if time_error:
        return time_error
    is_open = True
    if 'is_open' in request.data:
        is_open = parse_bool_input(request.data.get('is_open'))
        if is_open is None:
            return bad_request('Nilai is_open harus boolean.')
    session = AttendanceSession.objects.create(
        course=course,
        created_by=request.user,
        title=title,
        date=date,
        start_time=start_time,
        end_time=end_time,
        is_open=is_open,
    )
    return Response(
        {'session': _attendance_payload(session, request, access, detail=True)},
        status=201,
    )


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def attendance_detail(request, pk):
    session = get_object_or_404(
        AttendanceSession.objects.select_related(
            'course', 'course__teacher', 'created_by'
        ),
        pk=pk,
    )
    access = course_access(request.user, session.course)
    if not access:
        return forbidden()

    if request.method == 'GET':
        return Response({
            'session': _attendance_payload(session, request, access, detail=True)
        })

    if not can_manage_course(request.user, session.course):
        return forbidden('Hanya dosen pengampu yang bisa mengubah sesi presensi.')

    if request.method == 'DELETE':
        session.delete()
        return Response(status=204)

    if 'title' in request.data:
        title = (request.data.get('title') or '').strip()
        if not title:
            return bad_request('Topik presensi wajib diisi.')
        session.title = title
    if 'date' in request.data:
        date_value = (request.data.get('date') or '').strip()
        date = parse_date_input(date_value)
        if not date:
            return bad_request('Tanggal wajib diisi dengan format YYYY-MM-DD.')
        session.date = date
    if 'start_time' in request.data or 'end_time' in request.data:
        start_time, end_time, time_error = _parse_session_times(
            request.data, existing=session
        )
        if time_error:
            return time_error
        session.start_time = start_time
        session.end_time = end_time
    if 'is_open' in request.data:
        is_open = parse_bool_input(request.data.get('is_open'))
        if is_open is None:
            return bad_request('Nilai is_open harus boolean.')
        if is_open and attendance_window(session) == 'ended':
            return bad_request('Presensi sudah lewat waktu dan tidak bisa dibuka lagi.')
        session.is_open = is_open
    session.save()
    return Response({
        'session': _attendance_payload(session, request, access, detail=True)
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def attendance_check_in(request, pk):
    """Mahasiswa melakukan presensi sendiri saat sesi dibuka dosen."""
    session = get_object_or_404(
        AttendanceSession.objects.select_related(
            'course', 'course__teacher', 'created_by'
        ),
        pk=pk,
    )
    access = course_access(request.user, session.course)
    if not access:
        return forbidden()
    if access != 'mahasiswa':
        return forbidden('Hanya mahasiswa peserta yang bisa melakukan presensi sendiri.')

    member = CourseMember.objects.filter(
        course_id=session.course, user_id=request.user
    ).first()
    if member is None:
        return forbidden('Hanya mahasiswa peserta yang bisa melakukan presensi sendiri.')

    phase, effective_open = sync_attendance_session(session)
    if phase == 'upcoming':
        return bad_request(
            'Presensi belum waktunya. Jadwal presensi dimulai '
            f'{session.date:%d-%m-%Y} pukul {session.start_time:%H:%M}.'
        )
    if phase == 'ended':
        return bad_request('Presensi sudah ditutup karena melewati jam selesai.')
    if not effective_open:
        return bad_request('Presensi sedang ditutup oleh dosen.')

    status_value = (request.data.get('status') or '').strip() or 'present'
    if status_value == 'absent':
        return bad_request('Status Alfa diisi otomatis bila tidak melakukan presensi.')
    if status_value not in ('present', 'permitted', 'sick'):
        return bad_request('Status presensi tidak valid.')
    note = str(request.data.get('note') or '').strip()[:200]

    AttendanceRecord.objects.update_or_create(
        session=session,
        member=member,
        defaults={'status': status_value, 'note': note},
    )

    _, _, _, payload = _attendance_collection(
        session.course, access, request.user
    )
    current = next(
        (row for row in payload['sessions'] if row['id'] == session.id),
        None,
    )
    if current is None:
        current = attendance_session_to_dict(
            session,
            access=access,
            user=request.user,
            members=list(
                session.course.coursemember.select_related(
                    'user_id', 'user_id__profile'
                )
            ),
            records=list(
                session.records.select_related(
                    'member__user_id', 'member__user_id__profile'
                )
            ),
            detail=False,
        )
    return Response({
        'session': current,
        'summary': payload['summary'],
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def attendance_records(request, pk):
    session = get_object_or_404(
        AttendanceSession.objects.select_related(
            'course', 'course__teacher', 'created_by'
        ),
        pk=pk,
    )
    access = course_access(request.user, session.course)
    if not access:
        return forbidden()
    if not can_manage_course(request.user, session.course):
        return forbidden('Hanya dosen pengampu yang bisa mengisi presensi.')

    items = request.data.get('records')
    if not isinstance(items, list):
        return bad_request('Field records harus berupa daftar.')

    members = {
        member.id: member
        for member in session.course.coursemember.select_related(
            'user_id', 'user_id__profile'
        )
    }
    valid_statuses = {key for key, _ in ATTENDANCE_STATUSES}
    cleaned = {}
    for item in items:
        if not isinstance(item, dict):
            return bad_request('Format setiap record tidak valid.')
        try:
            member_id = int(item.get('member_id'))
        except (TypeError, ValueError):
            return bad_request('member_id tidak valid.')
        member = members.get(member_id)
        if member is None:
            return bad_request(
                f'Peserta {member_id} bukan anggota mata kuliah ini.'
            )
        status_value = item.get('status') or 'absent'
        if status_value not in valid_statuses:
            return bad_request('Status presensi tidak valid.')
        note = str(item.get('note') or '').strip()[:200]
        cleaned[member_id] = (member, status_value, note)

    with transaction.atomic():
        for member, status_value, note in cleaned.values():
            AttendanceRecord.objects.update_or_create(
                session=session,
                member=member,
                defaults={'status': status_value, 'note': note},
            )

    return Response({
        'session': _attendance_payload(session, request, access, detail=True)
    })
