"""Test tugas dan penanda keterlambatan pengumpulan."""
from datetime import timedelta

from django.utils import timezone

from ..models import Assignment
from .base import BaseAPITestCase


class LateSubmissionTests(BaseAPITestCase):
    def test_late_flag_follows_due_date(self):
        late_assignment = Assignment.objects.create(
            course=self.course,
            created_by=self.dosen,
            title='Lewat deadline',
            due_date=timezone.now() - timedelta(days=1),
        )
        ontime_assignment = Assignment.objects.create(
            course=self.course,
            created_by=self.dosen,
            title='Masih waktu',
            due_date=timezone.now() + timedelta(days=1),
        )
        student = self.client_for(self.mhs)

        late = student.post(
            f'/api/assignments/{late_assignment.id}/submit/',
            {'text': 'telat'},
            format='json',
        )
        ontime = student.post(
            f'/api/assignments/{ontime_assignment.id}/submit/',
            {'text': 'tepat'},
            format='json',
        )
        self.assertEqual(late.status_code, 201)
        self.assertTrue(late.data['submission']['is_late'])
        self.assertEqual(ontime.status_code, 201)
        self.assertFalse(ontime.data['submission']['is_late'])
