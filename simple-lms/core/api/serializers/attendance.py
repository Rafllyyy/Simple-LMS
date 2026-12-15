"""Serialisasi sesi presensi dan rekap kehadiran."""
from ...models import ATTENDANCE_STATUSES
from .common import clock, iso
from .users import user_to_dict
from ..services.attendance import sync_attendance_session


ATTENDANCE_STATUS_KEYS = [key for key, _ in ATTENDANCE_STATUSES]


ATTENDANCE_STATUS_LABELS = dict(ATTENDANCE_STATUSES)


def attendance_session_to_dict(
    session,
    *,
    access,
    user,
    records=None,
    members=None,
    detail=False,
):
    """Serialisasi sesi presensi.

    Record yang belum dibuat dianggap Alfa. Mahasiswa hanya menerima status
    miliknya sendiri + ringkasan jumlah, bukan daftar record peserta lain.
    """
    if members is None:
        members = list(
            session.course.coursemember.select_related(
                'user_id', 'user_id__profile'
            ).order_by('user_id__username')
        )
    if records is None:
        records = list(
            session.records.select_related(
                'member__user_id', 'member__user_id__profile'
            )
        )
    record_map = {record.member_id: record for record in records}
    counts = {key: 0 for key in ATTENDANCE_STATUS_KEYS}
    for member in members:
        record = record_map.get(member.id)
        status = record.status if record else 'absent'
        counts[status] = counts.get(status, 0) + 1

    phase, effective_open = sync_attendance_session(session)

    data = {
        'id': session.id,
        'course_id': session.course_id,
        'title': session.title,
        'date': iso(session.date),
        'start_time': clock(session.start_time),
        'end_time': clock(session.end_time),
        'is_open': session.is_open,
        'phase': phase,
        'can_check_in': effective_open,
        'created_by': (
            user_to_dict(session.created_by, public=True)
            if session.created_by
            else None
        ),
        'created_at': iso(session.created_at),
        'updated_at': iso(session.updated_at),
        'total_members': len(members),
        'counts': counts,
    }

    if access in ('admin', 'dosen'):
        if detail:
            data['records'] = []
            for member in members:
                record = record_map.get(member.id)
                status = record.status if record else 'absent'
                data['records'].append({
                    'id': record.id if record else None,
                    'member_id': member.id,
                    'user': user_to_dict(member.user_id),
                    'status': status,
                    'status_label': ATTENDANCE_STATUS_LABELS.get(status, status),
                    'note': record.note if record else '',
                })
    else:
        member = next(
            (m for m in members if m.user_id_id == user.id), None
        )
        record = record_map.get(member.id) if member else None
        status = record.status if record else 'absent'
        data['my_status'] = status
        data['my_status_label'] = ATTENDANCE_STATUS_LABELS.get(status, status)
        data['my_note'] = record.note if record else ''
    return data


def attendance_student_summary(sessions, members, records_by_session, user):
    """Rekap presensi milik satu mahasiswa di seluruh sesi mata kuliah."""
    member = next((m for m in members if m.user_id_id == user.id), None)
    counts = {key: 0 for key in ATTENDANCE_STATUS_KEYS}
    for session in sessions:
        record = None
        if member:
            record = next(
                (
                    item for item in records_by_session.get(session.id, [])
                    if item.member_id == member.id
                ),
                None,
            )
        status = record.status if record else 'absent'
        counts[status] = counts.get(status, 0) + 1
    total = len(sessions)
    present = counts.get('present', 0)
    return {
        'total_sessions': total,
        'counts': counts,
        'percentage': round((present / total) * 100, 2) if total else 0,
    }
