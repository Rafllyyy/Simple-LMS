"""Test buku nilai dan ekspor CSV."""
from datetime import timedelta

from django.utils import timezone

from ..models import (
    Assignment,
    CourseMember,
    Question,
    QuizAttempt,
    Submission,
)
from .base import BaseAPITestCase


class GradebookTests(BaseAPITestCase):
    def test_gradebook_normalizes_assignment_and_quiz_to_percent(self):
        assignment = Assignment.objects.create(
            course=self.course,
            created_by=self.dosen,
            title='Tugas 50',
            max_score=50,
        )
        member = CourseMember.objects.get(course_id=self.course, user_id=self.mhs)
        Submission.objects.create(
            assignment=assignment, member=member, text='jawaban', score=45
        )

        quiz, question = self.make_quiz()
        Question.objects.filter(pk=question.pk).update(points=100)
        QuizAttempt.objects.create(
            quiz=quiz,
            member=member,
            answers={str(question.id): 'B'},
            score=80,
            started_at=timezone.now() - timedelta(minutes=5),
            submitted_at=timezone.now(),
        )

        response = self.client_for(self.dosen).get(
            f'/api/courses/{self.course.id}/grades/'
        )
        self.assertEqual(response.status_code, 200)
        grades = response.data['grades']
        row = next(
            s for s in grades['students'] if s['user']['id'] == self.mhs.id
        )
        self.assertEqual(row['assignment_percents'][str(assignment.id)], 90.0)
        self.assertEqual(row['quiz_scores'][str(quiz.id)], 80.0)
        self.assertEqual(row['average'], 85.0)

    def test_student_gradebook_only_returns_own_row(self):
        response = self.client_for(self.mhs).get(
            f'/api/courses/{self.course.id}/grades/'
        )
        self.assertEqual(response.status_code, 200)
        grades = response.data['grades']
        self.assertEqual(grades['students'], [])
        self.assertEqual(grades['me']['user']['id'], self.mhs.id)

    def test_csv_export_and_permission(self):
        response = self.client_for(self.dosen).get(
            f'/api/courses/{self.course.id}/grades/export/'
        )
        self.assertEqual(response.status_code, 200)
        self.assertIn('text/csv', response['Content-Type'])
        self.assertIn('mhs1', response.content.decode())
        self.assertEqual(
            self.client_for(self.mhs)
            .get(f'/api/courses/{self.course.id}/grades/export/')
            .status_code,
            403,
        )
