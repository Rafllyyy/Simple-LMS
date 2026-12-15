"""Endpoint dashboard ringkasan dan health check."""
from django.contrib.auth.models import User
from django.utils import timezone

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from ...models import (
    Assignment,
    CourseMember,
    Quiz,
    QuizAttempt,
    Submission,
)
from ..serializers.courses import course_to_dict
from ..serializers.users import user_to_dict
from .courses import COURSE_ANNOTATIONS, visible_courses


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard(request):
    role, courses_qs = visible_courses(request.user)
    courses = list(courses_qs.annotate(**COURSE_ANNOTATIONS))

    if role == 'mahasiswa':
        member_ids = CourseMember.objects.filter(
            user_id=request.user, course_id__in=[c.id for c in courses]
        ).values_list('id', flat=True)
        total_assignments = Assignment.objects.filter(
            course__in=courses
        ).count()
        submitted = Submission.objects.filter(member_id__in=member_ids).count()
        published_quizzes = Quiz.objects.filter(course__in=courses, is_published=True)
        attempts = QuizAttempt.objects.filter(
            member_id__in=member_ids, submitted_at__isnull=False
        ).count()
        rows = []
        for course in courses:
            rows.append(course_to_dict(course, request.user, 'mahasiswa'))
        stats = {
            'courses': len(courses),
            'assignments': total_assignments,
            'assignments_done': submitted,
            'assignments_pending': max(total_assignments - submitted, 0),
            'quizzes': published_quizzes.count(),
            'quizzes_done': attempts,
        }
    elif role == 'dosen':
        course_ids = [c.id for c in courses]
        members = CourseMember.objects.filter(course_id__in=course_ids).count()
        ungraded = Submission.objects.filter(
            assignment__course_id__in=course_ids, score__isnull=True
        ).count()
        rows = [course_to_dict(c, request.user, 'dosen') for c in courses]
        stats = {
            'courses': len(courses),
            'students': members,
            'assignments': Assignment.objects.filter(course_id__in=course_ids).count(),
            'ungraded': ungraded,
            'quizzes': Quiz.objects.filter(course_id__in=course_ids).count(),
        }
    else:
        rows = [course_to_dict(c, request.user, 'admin') for c in courses]
        stats = {
            'courses': len(courses),
            'users': User.objects.filter(is_superuser=False).count(),
            'students': User.objects.filter(profile__role='mahasiswa').count(),
            'lecturers': User.objects.filter(profile__role='dosen').count(),
            'assignments': Assignment.objects.count(),
            'submissions': Submission.objects.count(),
        }

    return Response({
        'user': user_to_dict(request.user),
        'stats': stats,
        'courses': rows[:6],
    })


@api_view(['GET'])
@permission_classes([AllowAny])
def health(request):
    return Response({'status': 'ok', 'time': timezone.now().isoformat()})
