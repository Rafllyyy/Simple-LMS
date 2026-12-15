"""Endpoint kuis, soal, dan pengerjaan kuis."""
from datetime import timedelta

from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ...models import Question, Quiz, QuizAttempt
from ..helpers import (
    bad_request,
    forbidden,
    get_course_or_404,
)
from ..serializers.quizzes import question_to_dict, quiz_to_dict
from ..services.notifications import course_member_users, notify_users
from ..services.permissions import (
    can_manage_course,
    course_access,
    member_of,
)


def create_questions(quiz, questions):
    created = []
    for item in questions:
        text = (item.get('text') or '').strip()
        option_a = (item.get('option_a') or '').strip()
        option_b = (item.get('option_b') or '').strip()
        correct = (item.get('correct_option') or 'A').upper()
        if not text or not option_a or not option_b:
            continue
        if correct not in ('A', 'B', 'C', 'D'):
            continue
        created.append(Question.objects.create(
            quiz=quiz,
            text=text,
            option_a=option_a,
            option_b=option_b,
            option_c=(item.get('option_c') or '').strip(),
            option_d=(item.get('option_d') or '').strip(),
            correct_option=correct,
            points=int(item.get('points') or 1),
        ))
    return created


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def course_quizzes(request, pk):
    course = get_course_or_404(pk)
    access = course_access(request.user, course)
    if not access:
        return forbidden()

    if request.method == 'GET':
        quizzes = course.quizzes.all()
        if access == 'mahasiswa':
            quizzes = quizzes.filter(is_published=True)
        return Response({
            'quizzes': [quiz_to_dict(q, request.user, access) for q in quizzes]
        })

    if not can_manage_course(request.user, course):
        return forbidden('Hanya dosen pengampu yang bisa membuat kuis.')
    title = (request.data.get('title') or '').strip()
    if not title:
        return bad_request('Judul kuis wajib diisi.')
    is_published = bool(request.data.get('is_published', False))
    quiz = Quiz.objects.create(
        course=course,
        created_by=request.user,
        title=title,
        description=request.data.get('description', '-'),
        duration_minutes=int(request.data.get('duration_minutes') or 15),
        is_published=is_published,
    )
    create_questions(quiz, request.data.get('questions') or [])
    if is_published:
        notify_users(
            course_member_users(course),
            actor=request.user,
            course=course,
            kind='quiz',
            title=f'Kuis baru: {quiz.title}',
            message=f'Kuis tersedia di {course.name} selama {quiz.duration_minutes} menit.',
            url=f'/admin/courses/{course.id}?tab=kuis',
        )
    return Response({
        'quiz': quiz_to_dict(quiz, request.user, access, detail=True)
    }, status=201)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def quiz_detail(request, pk):
    quiz = get_object_or_404(
        Quiz.objects.select_related('course'), pk=pk
    )
    access = course_access(request.user, quiz.course)
    if not access:
        return forbidden()
    if request.method == 'GET':
        if access == 'mahasiswa' and not quiz.is_published:
            return forbidden('Kuis belum dipublikasikan.')
        return Response({'quiz': quiz_to_dict(quiz, request.user, access, detail=True)})

    if not can_manage_course(request.user, quiz.course):
        return forbidden('Hanya dosen pengampu yang bisa mengubah kuis.')
    if request.method == 'DELETE':
        quiz.delete()
        return Response(status=204)

    was_published = quiz.is_published
    if 'title' in request.data:
        title = (request.data.get('title') or '').strip()
        if not title:
            return bad_request('Judul kuis wajib diisi.')
        quiz.title = title
    if 'description' in request.data:
        quiz.description = request.data.get('description', '-')
    if 'duration_minutes' in request.data:
        try:
            duration = int(request.data.get('duration_minutes') or 15)
        except (TypeError, ValueError):
            return bad_request('Durasi harus berupa angka.')
        if duration <= 0:
            return bad_request('Durasi harus lebih dari 0 menit.')
        quiz.duration_minutes = duration
    if 'is_published' in request.data:
        raw = request.data.get('is_published')
        quiz.is_published = (
            raw if isinstance(raw, bool)
            else str(raw).lower() not in ('false', '0', 'no')
        )
    quiz.save()
    if not was_published and quiz.is_published:
        notify_users(
            course_member_users(quiz.course),
            actor=request.user,
            course=quiz.course,
            kind='quiz',
            title=f'Kuis dibuka: {quiz.title}',
            message=f'Kuis sekarang tersedia di {quiz.course.name}.',
            url=f'/admin/courses/{quiz.course_id}?tab=kuis',
        )
    return Response({
        'quiz': quiz_to_dict(quiz, request.user, access, detail=True)
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def quiz_start(request, pk):
    quiz = get_object_or_404(Quiz.objects.select_related('course'), pk=pk)
    if course_access(request.user, quiz.course) != 'mahasiswa':
        return forbidden('Hanya mahasiswa yang bisa mengerjakan kuis.')
    if not quiz.is_published:
        return forbidden('Kuis belum dipublikasikan.')
    member = member_of(request.user, quiz.course)
    if not member:
        return forbidden('Kamu belum terdaftar di mata kuliah ini.')

    attempt, created = QuizAttempt.objects.get_or_create(
        quiz=quiz, member=member
    )
    if attempt.submitted_at:
        return bad_request('Kamu sudah mengerjakan kuis ini.')
    if attempt.started_at is None:
        attempt.started_at = timezone.now()
        attempt.save(update_fields=['started_at'])

    deadline = attempt.started_at + timedelta(minutes=quiz.duration_minutes)
    remaining = int((deadline - timezone.now()).total_seconds())
    return Response({
        'attempt': {
            'id': attempt.id,
            'started_at': attempt.started_at.isoformat(),
            'deadline': deadline.isoformat(),
            'remaining_seconds': max(remaining, 0),
        },
        'quiz': quiz_to_dict(quiz, request.user, 'mahasiswa', detail=True),
    }, status=201 if created else 200)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def quiz_submit(request, pk):
    quiz = get_object_or_404(
        Quiz.objects.select_related('course').prefetch_related('questions'), pk=pk
    )
    if course_access(request.user, quiz.course) != 'mahasiswa':
        return forbidden('Hanya mahasiswa yang bisa mengerjakan kuis.')
    if not quiz.is_published:
        return forbidden('Kuis belum dipublikasikan.')
    member = member_of(request.user, quiz.course)
    if not member:
        return forbidden('Kamu belum terdaftar di mata kuliah ini.')

    answers = request.data.get('answers') or {}
    if not isinstance(answers, dict):
        return bad_request('Format jawaban tidak valid.')

    attempt, created = QuizAttempt.objects.get_or_create(
        quiz=quiz, member=member
    )
    if attempt.submitted_at:
        return bad_request('Kamu sudah mengerjakan kuis ini.')
    if attempt.started_at is None:
        attempt.started_at = timezone.now()

    deadline = attempt.started_at + timedelta(minutes=quiz.duration_minutes)
    expired = timezone.now() > deadline

    score = 0
    max_score = 0
    correct_count = 0
    for question in quiz.questions.all():
        max_score += question.points
        if (
            not expired
            and str(answers.get(str(question.id))).upper() == question.correct_option
        ):
            score += question.points
            correct_count += 1

    attempt.answers = {} if expired else answers
    attempt.score = score
    attempt.submitted_at = timezone.now()
    attempt.save()
    return Response({
        'attempt': {
            'id': attempt.id,
            'score': score,
            'max_score': max_score,
            'correct_count': correct_count,
            'question_count': quiz.questions.count(),
            'expired': expired,
        }
    }, status=201 if created else 200)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def quiz_questions(request, pk):
    quiz = get_object_or_404(Quiz.objects.select_related('course'), pk=pk)
    if not can_manage_course(request.user, quiz.course):
        return forbidden('Hanya dosen pengampu yang bisa mengelola soal.')
    if request.method == 'GET':
        return Response({
            'questions': [
                question_to_dict(q, include_answer=True) for q in quiz.questions.all()
            ]
        })
    if quiz.attempts.exists():
        return bad_request(
            'Soal tidak bisa ditambah setelah ada mahasiswa yang mengerjakan kuis.'
        )
    created = create_questions(quiz, [request.data])
    if not created:
        return bad_request('Pertanyaan, pilihan A/B, dan jawaban benar wajib diisi.')
    return Response({
        'question': question_to_dict(created[0], include_answer=True)
    }, status=201)


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def question_detail(request, pk):
    question = get_object_or_404(
        Question.objects.select_related('quiz__course'), pk=pk
    )
    quiz = question.quiz
    if not can_manage_course(request.user, quiz.course):
        return forbidden('Hanya dosen pengampu yang bisa mengelola soal.')
    if quiz.attempts.exists():
        return bad_request(
            'Soal tidak bisa diubah setelah ada mahasiswa yang mengerjakan kuis.'
        )
    if request.method == 'DELETE':
        question.delete()
        return Response(status=204)

    if 'text' in request.data:
        text = (request.data.get('text') or '').strip()
        if not text:
            return bad_request('Pertanyaan wajib diisi.')
        question.text = text
    for field in ('option_a', 'option_b', 'option_c', 'option_d'):
        if field in request.data:
            setattr(question, field, (request.data.get(field) or '').strip())
    if not question.option_a or not question.option_b:
        return bad_request('Pilihan A dan B wajib diisi.')
    if 'correct_option' in request.data:
        correct = (request.data.get('correct_option') or 'A').upper()
        if correct not in ('A', 'B', 'C', 'D'):
            return bad_request('Jawaban benar harus A, B, C, atau D.')
        question.correct_option = correct
    if 'points' in request.data:
        try:
            points = int(request.data.get('points') or 1)
        except (TypeError, ValueError):
            return bad_request('Poin harus berupa angka.')
        if points <= 0:
            return bad_request('Poin harus lebih dari 0.')
        question.points = points
    question.save()
    return Response({'question': question_to_dict(question, include_answer=True)})
