"""Test privasi kunci jawaban, timer, dan penguncian kuis."""
from datetime import timedelta

from django.utils import timezone

from ..models import QuizAttempt
from .base import BaseAPITestCase


class AnswerKeyPrivacyTests(BaseAPITestCase):
    def test_student_response_hides_correct_option(self):
        quiz, _ = self.make_quiz()
        response = self.client_for(self.mhs).get(f'/api/quizzes/{quiz.id}/')
        self.assertEqual(response.status_code, 200)
        questions = response.data['quiz']['questions']
        self.assertEqual(len(questions), 1)
        self.assertNotIn('correct_option', questions[0])

    def test_lecturer_and_admin_see_correct_option(self):
        quiz, _ = self.make_quiz()
        for user in (self.dosen, self.admin):
            response = self.client_for(user).get(f'/api/quizzes/{quiz.id}/')
            self.assertEqual(response.status_code, 200)
            self.assertEqual(
                response.data['quiz']['questions'][0]['correct_option'], 'B'
            )

    def test_student_cannot_open_raw_questions_endpoint(self):
        quiz, _ = self.make_quiz()
        response = self.client_for(self.mhs).get(
            f'/api/quizzes/{quiz.id}/questions/'
        )
        self.assertEqual(response.status_code, 403)


class QuizTimerAndLockTests(BaseAPITestCase):
    def test_expired_attempt_scores_zero(self):
        quiz, question = self.make_quiz(duration_minutes=1)
        student = self.client_for(self.mhs)

        start = student.post(f'/api/quizzes/{quiz.id}/start/')
        self.assertEqual(start.status_code, 201)
        self.assertGreaterEqual(start.data['attempt']['remaining_seconds'], 0)

        attempt = QuizAttempt.objects.get(quiz=quiz, member__user_id=self.mhs)
        attempt.started_at = timezone.now() - timedelta(minutes=2)
        attempt.save(update_fields=['started_at'])

        submit = student.post(
            f'/api/quizzes/{quiz.id}/submit/',
            {'answers': {str(question.id): 'B'}},
            format='json',
        )
        self.assertEqual(submit.status_code, 200)
        self.assertTrue(submit.data['attempt']['expired'])
        self.assertEqual(submit.data['attempt']['score'], 0)
        attempt.refresh_from_db()
        self.assertEqual(attempt.answers, {})

    def test_questions_locked_after_attempt_exists(self):
        quiz, question = self.make_quiz()
        self.client_for(self.mhs).post(f'/api/quizzes/{quiz.id}/start/')

        lecturer = self.client_for(self.dosen)
        create = lecturer.post(
            f'/api/quizzes/{quiz.id}/questions/',
            {
                'text': 'Soal tambahan?',
                'option_a': 'A',
                'option_b': 'B',
                'correct_option': 'A',
            },
            format='json',
        )
        self.assertEqual(create.status_code, 400)
        update = lecturer.patch(
            f'/api/questions/{question.id}/',
            {'points': 99},
            format='json',
        )
        self.assertEqual(update.status_code, 400)

    def test_duplicate_submit_is_rejected(self):
        quiz, question = self.make_quiz()
        student = self.client_for(self.mhs)
        payload = {'answers': {str(question.id): 'B'}}
        first = student.post(
            f'/api/quizzes/{quiz.id}/submit/', payload, format='json'
        )
        second = student.post(
            f'/api/quizzes/{quiz.id}/submit/', payload, format='json'
        )
        self.assertEqual(first.status_code, 201)
        self.assertEqual(second.status_code, 400)
