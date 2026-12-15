"""Test sesi presensi, presensi mandiri, dan aturan jadwal."""
from datetime import date, datetime, time, timezone as dt_timezone
from unittest.mock import patch

from ..models import AttendanceRecord, AttendanceSession, CourseMember
from .base import BaseAPITestCase


class AttendanceTests(BaseAPITestCase):
    def setUp(self):
        super().setUp()
        # Waktu lokal patokan: 10 Nov 2026 09:00 WIB (02:00 UTC).
        self.now = datetime(2026, 11, 10, 2, 0, tzinfo=dt_timezone.utc)
        patcher = patch(
            'django.utils.timezone.now', side_effect=lambda: self.now
        )
        patcher.start()
        self.addCleanup(patcher.stop)

    def make_session(self, **overrides):
        data = {
            'course': self.course,
            'created_by': self.dosen,
            'title': 'Pertemuan 1',
            'date': date(2026, 11, 10),
            'start_time': time(8, 0),
            'end_time': time(9, 40),
            'is_open': True,
        }
        data.update(overrides)
        return AttendanceSession.objects.create(**data)

    def test_manager_creates_session_and_missing_records_default_absent(self):
        response = self.client_for(self.dosen).post(
            f'/api/courses/{self.course.id}/attendance/',
            {
                'title': 'Pertemuan Awal',
                'date': '2026-11-10',
                'start_time': '08:00',
                'end_time': '09:40',
            },
            format='json',
        )
        self.assertEqual(response.status_code, 201)
        session = response.data['session']
        self.assertEqual(session['title'], 'Pertemuan Awal')
        self.assertEqual(session['date'], '2026-11-10')
        self.assertEqual(session['start_time'], '08:00')
        self.assertEqual(session['end_time'], '09:40')
        self.assertTrue(session['is_open'])
        self.assertEqual(session['total_members'], 2)
        self.assertEqual(
            session['counts'],
            {'present': 0, 'permitted': 0, 'sick': 0, 'absent': 2},
        )
        self.assertEqual(len(session['records']), 2)
        self.assertTrue(all(r['status'] == 'absent' for r in session['records']))
        self.assertTrue(all(r['status_label'] == 'Alfa' for r in session['records']))

        listing = self.client_for(self.dosen).get(
            f'/api/courses/{self.course.id}/attendance/'
        )
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(len(listing.data['sessions']), 1)
        self.assertNotIn('summary', listing.data)

    def test_invalid_session_payload_and_student_cannot_manage(self):
        dosen = self.client_for(self.dosen)
        for payload in (
            {'title': '', 'date': '2026-11-10', 'start_time': '08:00', 'end_time': '09:40'},
            {'title': 'Tanpa Tanggal', 'start_time': '08:00', 'end_time': '09:40'},
            {'title': 'Tanggal Salah', 'date': '2026-99-99', 'start_time': '08:00', 'end_time': '09:40'},
            {'title': 'Tanpa Jam', 'date': '2026-11-10'},
            {'title': 'Jam Salah', 'date': '2026-11-10', 'start_time': '25:00', 'end_time': '09:40'},
            {'title': 'Jam Terbalik', 'date': '2026-11-10', 'start_time': '10:00', 'end_time': '09:00'},
            {'title': 'Jam Sama', 'date': '2026-11-10', 'start_time': '08:00', 'end_time': '08:00'},
        ):
            response = dosen.post(
                f'/api/courses/{self.course.id}/attendance/',
                payload,
                format='json',
            )
            self.assertEqual(response.status_code, 400)

        student = self.client_for(self.mhs)
        response = student.post(
            f'/api/courses/{self.course.id}/attendance/',
            {'title': 'Percobaan', 'date': '2026-11-10', 'start_time': '08:00', 'end_time': '09:40'},
            format='json',
        )
        self.assertEqual(response.status_code, 403)

        outsider = self.client_for(self.outsider)
        self.assertEqual(
            outsider.get(f'/api/courses/{self.course.id}/attendance/').status_code,
            403,
        )
        self.assertEqual(
            outsider.post(
                f'/api/courses/{self.course.id}/attendance/',
                {'title': 'Percobaan', 'date': '2026-11-10', 'start_time': '08:00', 'end_time': '09:40'},
                format='json',
            ).status_code,
            403,
        )

    def test_manager_bulk_saves_and_updates_records(self):
        session = self.make_session()
        members = {
            member.user_id.username: member
            for member in CourseMember.objects.filter(course_id=self.course)
        }
        dosen = self.client_for(self.dosen)

        response = dosen.post(
            f'/api/attendance/{session.id}/records/',
            {
                'records': [
                    {
                        'member_id': members['mhs1'].id,
                        'status': 'present',
                        'note': 'Tepat waktu',
                    },
                    {
                        'member_id': members['mhs2'].id,
                        'status': 'sick',
                        'note': 'Surat dokter',
                    },
                ]
            },
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        data = response.data['session']
        self.assertEqual(data['counts']['present'], 1)
        self.assertEqual(data['counts']['sick'], 1)
        self.assertEqual(data['counts']['absent'], 0)
        self.assertEqual(AttendanceRecord.objects.filter(session=session).count(), 2)

        # Update satu record; record lain tetap.
        response = dosen.post(
            f'/api/attendance/{session.id}/records/',
            {
                'records': [
                    {
                        'member_id': members['mhs2'].id,
                        'status': 'permitted',
                        'note': 'Izin keluarga',
                    }
                ]
            },
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        data = response.data['session']
        self.assertEqual(data['counts']['present'], 1)
        self.assertEqual(data['counts']['permitted'], 1)
        self.assertEqual(data['counts']['sick'], 0)
        records = {row['member_id']: row for row in data['records']}
        self.assertEqual(records[members['mhs1'].id]['status'], 'present')
        self.assertEqual(records[members['mhs2'].id]['note'], 'Izin keluarga')

    def test_record_validation_and_student_permissions(self):
        session = self.make_session()
        member_mhs = CourseMember.objects.get(course_id=self.course, user_id=self.mhs)
        other_member = CourseMember.objects.create(
            course_id=self.other_course, user_id=self.outsider
        )
        dosen = self.client_for(self.dosen)

        bad_status = dosen.post(
            f'/api/attendance/{session.id}/records/',
            {'records': [{'member_id': member_mhs.id, 'status': 'bolos'}]},
            format='json',
        )
        self.assertEqual(bad_status.status_code, 400)
        self.assertEqual(AttendanceRecord.objects.filter(session=session).count(), 0)

        not_member = dosen.post(
            f'/api/attendance/{session.id}/records/',
            {'records': [{'member_id': other_member.id, 'status': 'present'}]},
            format='json',
        )
        self.assertEqual(not_member.status_code, 400)

        not_list = dosen.post(
            f'/api/attendance/{session.id}/records/',
            {'records': {'member_id': member_mhs.id, 'status': 'present'}},
            format='json',
        )
        self.assertEqual(not_list.status_code, 400)

        student = self.client_for(self.mhs)
        self.assertEqual(
            student.post(
                f'/api/attendance/{session.id}/records/',
                {'records': [{'member_id': member_mhs.id, 'status': 'present'}]},
                format='json',
            ).status_code,
            403,
        )
        self.assertEqual(
            student.patch(
                f'/api/attendance/{session.id}/',
                {'title': 'Ubah'},
                format='json',
            ).status_code,
            403,
        )
        self.assertEqual(
            student.delete(f'/api/attendance/{session.id}/').status_code,
            403,
        )

    def test_student_sees_only_own_status_and_summary(self):
        first = self.make_session(title='Pertemuan 1', date=date(2026, 11, 10))
        second = self.make_session(title='Pertemuan 2', date=date(2026, 11, 11))
        member_mhs = CourseMember.objects.get(course_id=self.course, user_id=self.mhs)
        member_mhs2 = CourseMember.objects.get(course_id=self.course, user_id=self.mhs2)
        AttendanceRecord.objects.create(
            session=first, member=member_mhs, status='present', note='Aktif'
        )
        AttendanceRecord.objects.create(
            session=first, member=member_mhs2, status='sick'
        )

        student = self.client_for(self.mhs)
        listing = student.get(f'/api/courses/{self.course.id}/attendance/')
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(len(listing.data['sessions']), 2)
        self.assertNotIn('mhs2', str(listing.data))
        for row in listing.data['sessions']:
            self.assertNotIn('records', row)
            self.assertIn('my_status', row)
        by_title = {row['title']: row for row in listing.data['sessions']}
        self.assertEqual(by_title['Pertemuan 1']['my_status'], 'present')
        self.assertEqual(by_title['Pertemuan 1']['my_note'], 'Aktif')
        self.assertEqual(by_title['Pertemuan 1']['counts']['sick'], 1)
        self.assertEqual(by_title['Pertemuan 2']['my_status'], 'absent')

        summary = listing.data['summary']
        self.assertEqual(summary['total_sessions'], 2)
        self.assertEqual(summary['counts']['present'], 1)
        self.assertEqual(summary['counts']['absent'], 1)
        self.assertEqual(summary['percentage'], 50.0)

        detail = student.get(f'/api/attendance/{first.id}/')
        self.assertEqual(detail.status_code, 200)
        self.assertNotIn('records', detail.data['session'])
        self.assertEqual(detail.data['session']['my_status'], 'present')

        other_detail = student.get(f'/api/attendance/{second.id}/')
        self.assertEqual(other_detail.data['session']['my_status'], 'absent')

        outsider = self.client_for(self.outsider)
        self.assertEqual(
            outsider.get(f'/api/attendance/{first.id}/').status_code, 403
        )

    def test_manager_updates_and_deletes_session_with_records(self):
        session = self.make_session()
        member_mhs = CourseMember.objects.get(course_id=self.course, user_id=self.mhs)
        AttendanceRecord.objects.create(
            session=session, member=member_mhs, status='present'
        )
        dosen = self.client_for(self.dosen)
        response = dosen.patch(
            f'/api/attendance/{session.id}/',
            {
                'title': 'Pertemuan Revisi',
                'date': '2026-11-12',
                'start_time': '10:00',
                'end_time': '11:30',
            },
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['session']['title'], 'Pertemuan Revisi')
        self.assertEqual(response.data['session']['date'], '2026-11-12')
        self.assertEqual(response.data['session']['start_time'], '10:00')
        self.assertEqual(response.data['session']['end_time'], '11:30')

        invalid = dosen.patch(
            f'/api/attendance/{session.id}/',
            {'date': 'bukan-tanggal'},
            format='json',
        )
        self.assertEqual(invalid.status_code, 400)

        invalid_time = dosen.patch(
            f'/api/attendance/{session.id}/',
            {'start_time': '12:00'},
            format='json',
        )
        self.assertEqual(invalid_time.status_code, 400)

        invalid_open = dosen.patch(
            f'/api/attendance/{session.id}/',
            {'is_open': 'mungkin'},
            format='json',
        )
        self.assertEqual(invalid_open.status_code, 400)

        deleted = dosen.delete(f'/api/attendance/{session.id}/')
        self.assertEqual(deleted.status_code, 204)
        self.assertFalse(AttendanceSession.objects.filter(pk=session.pk).exists())
        self.assertFalse(AttendanceRecord.objects.filter(session_id=session.pk).exists())

    def test_student_self_check_in_and_lecturer_open_close(self):
        session = self.make_session()
        student = self.client_for(self.mhs)
        other_student = self.client_for(self.mhs2)
        dosen = self.client_for(self.dosen)
        outsider = self.client_for(self.outsider)

        first = student.post(
            f'/api/attendance/{session.id}/check-in/',
            {'status': 'present', 'note': 'Hadir di kelas'},
            format='json',
        )
        self.assertEqual(first.status_code, 200)
        self.assertEqual(first.data['session']['my_status'], 'present')
        self.assertEqual(first.data['session']['my_note'], 'Hadir di kelas')
        self.assertEqual(first.data['session']['start_time'], '08:00')
        self.assertEqual(first.data['session']['end_time'], '09:40')
        self.assertTrue(first.data['session']['is_open'])
        self.assertEqual(first.data['session']['counts']['present'], 1)
        self.assertEqual(first.data['session']['counts']['absent'], 1)
        self.assertNotIn('records', first.data['session'])
        self.assertEqual(first.data['summary']['total_sessions'], 1)
        self.assertEqual(first.data['summary']['counts']['present'], 1)
        self.assertEqual(first.data['summary']['percentage'], 100.0)

        updated = student.post(
            f'/api/attendance/{session.id}/check-in/',
            {'status': 'sick', 'note': 'Demam'},
            format='json',
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.data['session']['my_status'], 'sick')
        self.assertEqual(updated.data['session']['counts']['sick'], 1)
        self.assertEqual(updated.data['session']['counts']['present'], 0)
        self.assertEqual(updated.data['summary']['counts']['sick'], 1)
        self.assertEqual(
            AttendanceRecord.objects.filter(session=session).count(), 1
        )

        for bad_status in ('absent', 'bolos'):
            bad = student.post(
                f'/api/attendance/{session.id}/check-in/',
                {'status': bad_status},
                format='json',
            )
            self.assertEqual(bad.status_code, 400)

        self.assertEqual(
            outsider.post(
                f'/api/attendance/{session.id}/check-in/',
                {'status': 'present'},
                format='json',
            ).status_code,
            403,
        )
        self.assertEqual(
            dosen.post(
                f'/api/attendance/{session.id}/check-in/',
                {'status': 'present'},
                format='json',
            ).status_code,
            403,
        )

        closed = dosen.patch(
            f'/api/attendance/{session.id}/',
            {'is_open': False},
            format='json',
        )
        self.assertEqual(closed.status_code, 200)
        self.assertFalse(closed.data['session']['is_open'])
        blocked = other_student.post(
            f'/api/attendance/{session.id}/check-in/',
            {'status': 'present'},
            format='json',
        )
        self.assertEqual(blocked.status_code, 400)

        opened = dosen.patch(
            f'/api/attendance/{session.id}/',
            {'is_open': True},
            format='json',
        )
        self.assertTrue(opened.data['session']['is_open'])
        second = other_student.post(
            f'/api/attendance/{session.id}/check-in/',
            {'status': 'permitted', 'note': 'Izin lomba'},
            format='json',
        )
        self.assertEqual(second.status_code, 200)
        self.assertEqual(second.data['session']['my_status'], 'permitted')
        self.assertEqual(second.data['session']['counts']['permitted'], 1)
        self.assertEqual(second.data['session']['counts']['sick'], 1)
        self.assertEqual(second.data['summary']['counts']['permitted'], 1)

    def test_schedule_gating_auto_close_and_blocked_reopen(self):
        student = self.client_for(self.mhs)
        dosen = self.client_for(self.dosen)
        list_url = f'/api/courses/{self.course.id}/attendance/'

        upcoming = self.make_session(
            title='Belum Waktunya',
            start_time=time(10, 0),
            end_time=time(11, 0),
        )
        early = student.post(
            f'/api/attendance/{upcoming.id}/check-in/',
            {'status': 'present'},
            format='json',
        )
        self.assertEqual(early.status_code, 400)
        self.assertIn('belum waktunya', early.data['detail'])
        self.assertEqual(
            AttendanceRecord.objects.filter(session=upcoming).count(), 0
        )
        row = next(
            item for item in dosen.get(list_url).data['sessions']
            if item['id'] == upcoming.id
        )
        self.assertEqual(row['phase'], 'upcoming')
        self.assertFalse(row['can_check_in'])
        self.assertTrue(row['is_open'])

        current = self.make_session(
            title='Sedang Berlangsung',
            start_time=time(9, 0),
            end_time=time(10, 0),
        )
        row = next(
            item for item in student.get(list_url).data['sessions']
            if item['id'] == current.id
        )
        self.assertEqual(row['phase'], 'open')
        self.assertTrue(row['can_check_in'])
        on_time = student.post(
            f'/api/attendance/{current.id}/check-in/',
            {'status': 'present'},
            format='json',
        )
        self.assertEqual(on_time.status_code, 200)

        expired = self.make_session(
            title='Sudah Lewat',
            start_time=time(7, 0),
            end_time=time(8, 0),
        )
        # Lewat 1 detik dari jam selesai sesi berjalan (10:00:01 WIB).
        self.now = datetime(2026, 11, 10, 3, 0, 1, tzinfo=dt_timezone.utc)
        listing = dosen.get(list_url).data['sessions']
        expired_row = next(
            item for item in listing if item['id'] == expired.id
        )
        current_row = next(
            item for item in listing if item['id'] == current.id
        )
        for row in (expired_row, current_row):
            self.assertEqual(row['phase'], 'ended')
            self.assertFalse(row['is_open'])
            self.assertFalse(row['can_check_in'])
        expired.refresh_from_db()
        current.refresh_from_db()
        self.assertFalse(expired.is_open)
        self.assertFalse(current.is_open)

        late = student.post(
            f'/api/attendance/{expired.id}/check-in/',
            {'status': 'present'},
            format='json',
        )
        self.assertEqual(late.status_code, 400)
        self.assertIn('melewati jam selesai', late.data['detail'])
        self.assertEqual(
            AttendanceRecord.objects.filter(session=expired).count(), 0
        )

        reopen = dosen.patch(
            f'/api/attendance/{expired.id}/',
            {'is_open': True},
            format='json',
        )
        self.assertEqual(reopen.status_code, 400)
        expired.refresh_from_db()
        self.assertFalse(expired.is_open)
