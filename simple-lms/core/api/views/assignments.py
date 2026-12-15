"""Endpoint tugas, pengumpulan, dan penilaian."""
from django.shortcuts import get_object_or_404
from django.utils import timezone

from rest_framework.decorators import (
    api_view,
    parser_classes,
    permission_classes,
)
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ...models import Assignment, Submission
from ..helpers import (
    bad_request,
    forbidden,
    get_course_or_404,
    parse_datetime_input,
    validate_upload,
)
from ..serializers.assignments import assignment_to_dict, submission_to_dict
from ..services.notifications import course_member_users, notify_users
from ..services.permissions import (
    can_manage_course,
    course_access,
    member_of,
)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def course_assignments(request, pk):
    course = get_course_or_404(pk)
    access = course_access(request.user, course)
    if not access:
        return forbidden()

    if request.method == 'GET':
        return Response({
            'assignments': [
                assignment_to_dict(a, request.user, access)
                for a in course.assignments.all()
            ]
        })

    if not can_manage_course(request.user, course):
        return forbidden('Hanya dosen pengampu yang bisa membuat tugas.')
    title = (request.data.get('title') or '').strip()
    if not title:
        return bad_request('Judul tugas wajib diisi.')
    due_date = parse_datetime_input(request.data.get('due_date'))
    if request.data.get('due_date') and due_date is None:
        return bad_request('Format batas pengumpulan tidak valid.')
    try:
        max_score = int(request.data.get('max_score') or 100)
    except (TypeError, ValueError):
        return bad_request('Nilai maksimal harus berupa angka.')
    if max_score <= 0:
        return bad_request('Nilai maksimal harus lebih dari 0.')

    assignment = Assignment.objects.create(
        course=course,
        created_by=request.user,
        title=title,
        description=request.data.get('description', '-'),
        due_date=due_date,
        max_score=max_score,
    )
    due_text = (
        f' Batas pengumpulan: {due_date.strftime("%d/%m/%Y %H:%M")}.'
        if due_date else ''
    )
    notify_users(
        course_member_users(course),
        actor=request.user,
        course=course,
        kind='assignment',
        title=f'Tugas baru: {assignment.title}',
        message=f'Tugas baru di {course.name}.{due_text}',
        url=f'/admin/courses/{course.id}?tab=tugas',
    )
    return Response({
        'assignment': assignment_to_dict(assignment, request.user, access)
    }, status=201)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def assignment_detail(request, pk):
    assignment = get_object_or_404(
        Assignment.objects.select_related('course', 'course__teacher'), pk=pk
    )
    access = course_access(request.user, assignment.course)
    if not access:
        return forbidden()
    if request.method == 'GET':
        return Response({
            'assignment': assignment_to_dict(assignment, request.user, access, detail=True)
        })

    if not can_manage_course(request.user, assignment.course):
        return forbidden('Hanya dosen pengampu yang bisa mengubah tugas.')
    if request.method == 'DELETE':
        assignment.delete()
        return Response(status=204)

    if 'title' in request.data:
        title = (request.data.get('title') or '').strip()
        if not title:
            return bad_request('Judul tugas wajib diisi.')
        assignment.title = title
    if 'description' in request.data:
        assignment.description = request.data.get('description', '-')
    if 'due_date' in request.data:
        due_date = parse_datetime_input(request.data.get('due_date'))
        if request.data.get('due_date') and due_date is None:
            return bad_request('Format batas pengumpulan tidak valid.')
        assignment.due_date = due_date
    if 'max_score' in request.data:
        try:
            max_score = int(request.data.get('max_score') or 100)
        except (TypeError, ValueError):
            return bad_request('Nilai maksimal harus berupa angka.')
        if max_score <= 0:
            return bad_request('Nilai maksimal harus lebih dari 0.')
        if assignment.submissions.filter(score__isnull=False).exists() and max_score < assignment.max_score:
            return bad_request(
                'Nilai maksimal tidak boleh diturunkan setelah ada nilai yang diberikan.'
            )
        assignment.max_score = max_score
    assignment.save()
    return Response({
        'assignment': assignment_to_dict(
            assignment, request.user, access, detail=True
        )
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def assignment_submit(request, pk):
    assignment = get_object_or_404(
        Assignment.objects.select_related('course'), pk=pk
    )
    if course_access(request.user, assignment.course) != 'mahasiswa':
        return forbidden('Hanya mahasiswa peserta mata kuliah yang bisa mengumpulkan tugas.')
    member = member_of(request.user, assignment.course)
    if not member:
        return forbidden('Kamu belum terdaftar di mata kuliah ini.')

    submission, created = Submission.objects.get_or_create(
        assignment=assignment, member=member
    )
    submission.text = request.data.get('text', submission.text or '')
    uploaded = request.FILES.get('file')
    upload_error = validate_upload(uploaded)
    if upload_error:
        return bad_request(upload_error)
    if uploaded:
        submission.file = uploaded
    if not submission.text and not submission.file:
        return bad_request('Isi jawaban atau lampiran wajib diisi.')
    submission.is_late = bool(
        assignment.due_date and timezone.now() > assignment.due_date
    )
    submission.save()
    return Response({
        'submission': submission_to_dict(submission, include_member=False),
        'updated': not created,
    }, status=201 if created else 200)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def submission_grade(request, pk):
    submission = get_object_or_404(
        Submission.objects.select_related('assignment__course', 'member'), pk=pk
    )
    if not can_manage_course(request.user, submission.assignment.course):
        return forbidden('Hanya dosen pengampu yang bisa menilai.')
    try:
        score = float(request.data.get('score'))
    except (TypeError, ValueError):
        return bad_request('Nilai harus berupa angka.')
    max_score = submission.assignment.max_score
    if score < 0 or score > max_score:
        return bad_request(f'Nilai harus di antara 0 dan {max_score}.')
    submission.score = score
    submission.feedback = request.data.get('feedback', '')
    submission.graded_by = request.user
    submission.graded_at = timezone.now()
    submission.save()
    notify_users(
        [submission.member.user_id],
        actor=request.user,
        course=submission.assignment.course,
        kind='grade',
        title=f'Nilai tugas: {submission.assignment.title}',
        message=f'Skor {score:g} dari {max_score} untuk {submission.assignment.course.name}.',
        url=f'/admin/courses/{submission.assignment.course_id}?tab=tugas',
    )
    return Response({'submission': submission_to_dict(submission)})
