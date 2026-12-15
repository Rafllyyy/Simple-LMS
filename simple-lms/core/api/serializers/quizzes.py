"""Serialisasi kuis, soal, dan percobaan kuis."""
from ...models import QuizAttempt
from .common import iso
from .users import user_to_dict
from ..services.permissions import member_of


def question_to_dict(question, include_answer=False):
    data = {
        'id': question.id,
        'text': question.text,
        'option_a': question.option_a,
        'option_b': question.option_b,
        'option_c': question.option_c,
        'option_d': question.option_d,
        'points': question.points,
    }
    if include_answer:
        data['correct_option'] = question.correct_option
    return data


def quiz_to_dict(quiz, user, access, detail=False):
    questions = quiz.questions.all()
    max_score = sum(q.points for q in questions)
    data = {
        'id': quiz.id,
        'title': quiz.title,
        'description': quiz.description,
        'duration_minutes': quiz.duration_minutes,
        'is_published': quiz.is_published,
        'question_count': len(questions),
        'max_score': max_score,
        'created_at': iso(quiz.created_at),
    }

    if access in ('admin', 'dosen'):
        submitted_attempts = quiz.attempts.filter(submitted_at__isnull=False)
        data['attempt_count'] = submitted_attempts.count()
        if detail:
            data['questions'] = [question_to_dict(q, include_answer=True) for q in questions]
            data['attempts'] = [
                {
                    'id': a.id,
                    'member': {
                        'id': a.member.id,
                        'user': user_to_dict(a.member.user_id),
                    },
                    'score': a.score,
                    'started_at': iso(a.started_at),
                    'submitted_at': iso(a.submitted_at),
                }
                for a in submitted_attempts.select_related('member__user_id')
            ]
    else:
        member = member_of(user, quiz.course)
        attempt = None
        if member:
            attempt = QuizAttempt.objects.filter(
                quiz=quiz, member=member, submitted_at__isnull=False
            ).first()
        data['my_attempt'] = {
            'id': attempt.id,
            'score': attempt.score,
            'started_at': iso(attempt.started_at),
            'submitted_at': iso(attempt.submitted_at),
        } if attempt else None
        if detail:
            data['questions'] = [question_to_dict(q) for q in questions]
    return data
