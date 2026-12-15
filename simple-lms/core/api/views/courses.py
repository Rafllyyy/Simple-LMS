"""Endpoint mata kuliah dan peserta mata kuliah."""
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ...models import Course, CourseMember
from ..helpers import (
    bad_request,
    forbidden,
    get_course_or_404,
)
from ..serializers.assignments import assignment_to_dict
from ..serializers.contents import (
    announcement_to_dict,
    content_to_dict,
)
from ..serializers.courses import course_to_dict
from ..serializers.forum import forum_topic_to_dict
from ..serializers.quizzes import quiz_to_dict
from ..serializers.users import role_of, user_to_dict
from ..services.notifications import notify_users
from ..services.permissions import (
    can_manage_course,
    course_access,
    member_of,
)


COURSE_ANNOTATIONS = dict(
    member_count=Count('coursemember', distinct=True),
    content_count=Count('contents', distinct=True),
    assignment_count=Count('assignments', distinct=True),
    quiz_count=Count('quizzes', distinct=True),
    announcement_count=Count('announcements', distinct=True),
    forum_count=Count('forum_topics', distinct=True),
)


def visible_courses(user):
    role = role_of(user)
    qs = Course.objects.select_related('teacher', 'teacher__profile')
    if role == 'admin':
        return role, qs
    if role == 'dosen':
        return role, qs.filter(
            Q(teacher=user) | Q(coursemember__user_id=user), is_active=True
        ).distinct()
    return role, qs.filter(coursemember__user_id=user, is_active=True).distinct()



@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def course_list(request):
    role, qs = visible_courses(request.user)

    if request.method == 'POST':
        if role != 'admin':
            return forbidden('Hanya admin yang bisa menambah mata kuliah.')

        name = (request.data.get('name') or '').strip()
        code = (request.data.get('code') or '').strip().upper()
        if not name:
            return bad_request('Nama mata kuliah wajib diisi.')
        if not code:
            return bad_request('Kode mata kuliah wajib diisi.')
        if Course.objects.filter(code__iexact=code).exists():
            return bad_request('Kode mata kuliah sudah dipakai.')

        teacher = User.objects.filter(
            pk=request.data.get('teacher_id'), is_active=True
        ).first()
        if teacher is None:
            return bad_request('Dosen pengampu wajib dipilih.')
        if role_of(teacher) != 'dosen':
            return bad_request('Pengguna yang dipilih bukan dosen.')

        raw_active = request.data.get('is_active', True)
        is_active = (
            raw_active
            if isinstance(raw_active, bool)
            else str(raw_active).lower() not in ('false', '0', 'no')
        )

        course = Course.objects.create(
            code=code,
            name=name,
            description=(request.data.get('description') or '').strip() or '-',
            teacher=teacher,
            is_active=is_active,
        )
        course = Course.objects.select_related('teacher', 'teacher__profile').get(
            pk=course.pk
        )
        return Response(
            {'course': course_to_dict(course, request.user, 'admin')},
            status=status.HTTP_201_CREATED,
        )

    q = (request.query_params.get('q') or '').strip()
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(code__icontains=q))
    status_filter = (request.query_params.get('status') or '').strip()
    if status_filter == 'active':
        qs = qs.filter(is_active=True)
    elif status_filter == 'inactive':
        qs = qs.filter(is_active=False)

    qs = qs.annotate(**COURSE_ANNOTATIONS)
    courses = []
    for course in qs:
        access = (
            'admin' if role == 'admin'
            else ('dosen' if course.teacher_id == request.user.id else 'mahasiswa')
        )
        courses.append(course_to_dict(course, request.user, access))
    return Response({'courses': courses})


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def course_detail(request, pk):
    course = get_course_or_404(pk)
    access = course_access(request.user, course)
    if not access:
        return forbidden()
    if request.method == 'GET':
        data = course_to_dict(course, request.user, access)
        data['contents'] = [
            content_to_dict(c) for c in course.contents.all()
        ]
        data['announcements'] = [
            announcement_to_dict(a)
            for a in course.announcements.select_related('author')
        ]
        data['assignments'] = [
            assignment_to_dict(a, request.user, access)
            for a in course.assignments.all()
        ]
        data['quizzes'] = [
            quiz_to_dict(q, request.user, access)
            for q in course.quizzes.all()
        ]
        data['forum_topics'] = [
            forum_topic_to_dict(t)
            for t in course.forum_topics.select_related('author')
        ]
        return Response({'course': data})

    if role_of(request.user) != 'admin':
        return forbidden('Hanya admin yang bisa mengubah atau menghapus mata kuliah.')

    if request.method == 'DELETE':
        with transaction.atomic():
            # Lepas relasi induk-anak materi agar penghapusan tidak terhalang RESTRICT.
            course.contents.filter(parent_id__isnull=False).update(parent_id=None)
            course.contents.all().delete()
            course.assignments.all().delete()
            course.quizzes.all().delete()
            course.forum_topics.all().delete()
            course.announcements.all().delete()
            course.coursemember.all().delete()
            course.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    if 'code' in request.data:
        code = (request.data.get('code') or '').strip().upper()
        if not code:
            return bad_request('Kode mata kuliah wajib diisi.')
        if (
            Course.objects.filter(code__iexact=code)
            .exclude(pk=course.pk)
            .exists()
        ):
            return bad_request('Kode mata kuliah sudah dipakai.')
        course.code = code
    if 'name' in request.data:
        name = (request.data.get('name') or '').strip()
        if not name:
            return bad_request('Nama mata kuliah wajib diisi.')
        course.name = name
    if 'description' in request.data:
        course.description = (request.data.get('description') or '').strip() or '-'
    if 'teacher_id' in request.data:
        teacher = User.objects.filter(
            pk=request.data.get('teacher_id'), is_active=True
        ).first()
        if teacher is None:
            return bad_request('Dosen pengampu tidak ditemukan.')
        if role_of(teacher) != 'dosen':
            return bad_request('Pengguna yang dipilih bukan dosen.')
        course.teacher = teacher
    if 'is_active' in request.data:
        raw_active = request.data.get('is_active')
        course.is_active = (
            raw_active
            if isinstance(raw_active, bool)
            else str(raw_active).lower() not in ('false', '0', 'no')
        )
    try:
        course.save()
    except IntegrityError:
        return bad_request('Kode mata kuliah sudah dipakai.')
    return Response({'course': course_to_dict(course, request.user, 'admin')})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def course_join(request):
    if role_of(request.user) != 'mahasiswa':
        return forbidden('Hanya mahasiswa yang bisa bergabung ke mata kuliah.')
    code = (request.data.get('code') or '').strip()
    course = Course.objects.filter(code__iexact=code).first()
    if not course:
        return Response(
            {'detail': 'Kode mata kuliah tidak ditemukan.'},
            status=status.HTTP_404_NOT_FOUND,
        )
    if not course.is_active:
        return bad_request('Mata kuliah ini sedang tidak aktif.')
    member, created = CourseMember.objects.get_or_create(
        course_id=course, user_id=request.user
    )
    if created:
        notify_users(
            [course.teacher],
            actor=request.user,
            course=course,
            kind='enrollment',
            title=f'Peserta baru di {course.name}',
            message=f'{request.user.get_full_name() or request.user.username} bergabung ke mata kuliah.',
            url=f'/admin/courses/{course.id}?tab=peserta',
        )
    return Response({
        'detail': 'Berhasil bergabung.' if created else 'Kamu sudah terdaftar di mata kuliah ini.',
        'course': course_to_dict(course, request.user, 'mahasiswa'),
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def course_leave(request, pk):
    if role_of(request.user) != 'mahasiswa':
        return forbidden('Hanya mahasiswa yang bisa keluar dari mata kuliah.')
    course = get_course_or_404(pk)
    member = member_of(request.user, course)
    if not member:
        return bad_request('Kamu belum terdaftar di mata kuliah ini.')
    member.delete()
    return Response({'detail': 'Kamu berhasil keluar dari mata kuliah.'})


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def course_participants(request, pk):
    course = get_course_or_404(pk)
    access = course_access(request.user, course)
    if not access:
        return forbidden()

    if request.method == 'GET':
        members = course.coursemember.select_related(
            'user_id', 'user_id__profile'
        ).order_by('user_id__username')
        return Response({
            'participants': [
                {
                    'id': member.id,
                    'user': user_to_dict(member.user_id),
                    'roles': member.roles,
                    'joined_at': member.created_at.isoformat(),
                }
                for member in members
            ],
            'teacher': user_to_dict(course.teacher),
        })

    if not can_manage_course(request.user, course):
        return forbidden('Hanya dosen pengampu yang bisa menambah peserta.')

    user = None
    user_id = request.data.get('user_id')
    username = (request.data.get('username') or '').strip()
    if user_id:
        user = User.objects.filter(pk=user_id).first()
    elif username:
        user = User.objects.filter(username__iexact=username).first()
    if user is None:
        return bad_request('Pengguna tidak ditemukan.')
    if role_of(user) != 'mahasiswa':
        return bad_request('Hanya pengguna dengan role mahasiswa yang bisa menjadi peserta.')
    if CourseMember.objects.filter(course_id=course, user_id=user).exists():
        return bad_request('Pengguna sudah menjadi peserta mata kuliah ini.')
    member = CourseMember.objects.create(course_id=course, user_id=user)
    notify_users(
        [user],
        actor=request.user,
        course=course,
        kind='enrollment',
        title=f'Kamu ditambahkan ke {course.name}',
        message=f'{request.user.get_full_name() or request.user.username} menambahkanmu sebagai peserta.',
        url=f'/admin/courses/{course.id}?tab=peserta',
    )
    return Response({
        'participant': {
            'id': member.id,
            'user': user_to_dict(user),
            'roles': member.roles,
            'joined_at': member.created_at.isoformat(),
        }
    }, status=201)


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def course_participant_detail(request, pk, member_pk):
    course = get_course_or_404(pk)
    if not can_manage_course(request.user, course):
        return forbidden('Hanya dosen pengampu yang bisa mengeluarkan peserta.')
    member = get_object_or_404(
        CourseMember.objects.select_related('user_id'), pk=member_pk, course_id=course
    )
    user = member.user_id
    member.delete()
    notify_users(
        [user],
        actor=request.user,
        course=course,
        kind='enrollment',
        title=f'Kamu dikeluarkan dari {course.name}',
        message='Kamu tidak lagi terdaftar sebagai peserta mata kuliah ini.',
        url=f'/admin/courses/{course.id}',
    )
    return Response(status=204)


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def course_regenerate_code(request, pk):
    course = get_course_or_404(pk)
    if not can_manage_course(request.user, course):
        return forbidden('Hanya dosen pengampu yang bisa mengganti kode.')
    base = ''.join(ch for ch in course.name.upper() if ch.isalnum())[:4] or 'MK'
    for _ in range(100):
        candidate = f'{base}{Course.objects.count() + 1:02d}'
        if not Course.objects.filter(code__iexact=candidate).exists():
            course.code = candidate
            course.save(update_fields=['code'])
            return Response({'code': course.code})
    return bad_request('Gagal membuat kode baru, coba lagi.')
