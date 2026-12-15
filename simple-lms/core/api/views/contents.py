"""Endpoint materi, komentar materi, dan pengumuman."""
from django.shortcuts import get_object_or_404

from rest_framework.decorators import (
    api_view,
    parser_classes,
    permission_classes,
)
from rest_framework.parsers import FormParser, JSONParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ...models import Announcement, Comment, CourseContent
from ..helpers import (
    bad_request,
    forbidden,
    get_course_or_404,
    validate_upload,
)
from ..serializers.contents import (
    announcement_to_dict,
    comment_to_dict,
    content_to_dict,
)
from ..services.notifications import course_member_users, notify_users
from ..services.permissions import (
    can_manage_course,
    course_access,
    member_of,
)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def course_contents(request, pk):
    course = get_course_or_404(pk)
    access = course_access(request.user, course)
    if not access:
        return forbidden()

    if request.method == 'GET':
        return Response({
            'contents': [content_to_dict(c) for c in course.contents.all()]
        })

    if not can_manage_course(request.user, course):
        return forbidden('Hanya dosen pengampu yang bisa menambah materi.')
    name = (request.data.get('name') or '').strip()
    if not name:
        return bad_request('Judul materi wajib diisi.')
    uploaded = request.FILES.get('file_attachment')
    upload_error = validate_upload(uploaded)
    if upload_error:
        return bad_request(upload_error)
    content = CourseContent.objects.create(
        course_id=course,
        name=name,
        description=request.data.get('description', '-'),
        video_url=request.data.get('video_url') or None,
        file_attachment=uploaded,
        order=int(request.data.get('order') or 0),
    )
    notify_users(
        course_member_users(course),
        actor=request.user,
        course=course,
        kind='content',
        title=f'Materi baru: {content.name}',
        message=f'Materi baru ditambahkan di {course.name}.',
        url=f'/admin/courses/{course.id}?tab=materi',
    )
    return Response({'content': content_to_dict(content)}, status=201)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def content_detail(request, pk):
    content = get_object_or_404(
        CourseContent.objects.select_related('course_id'), pk=pk
    )
    course = content.course_id
    if not course_access(request.user, course):
        return forbidden()
    if request.method == 'GET':
        return Response({'content': content_to_dict(content)})
    if not can_manage_course(request.user, course):
        return forbidden('Hanya dosen pengampu yang bisa mengubah materi.')
    if request.method == 'DELETE':
        # Lepas sub-materi agar penghapusan tidak terhalang RESTRICT.
        content.subcontents.update(parent_id=None)
        content.delete()
        return Response(status=204)

    if 'name' in request.data:
        name = (request.data.get('name') or '').strip()
        if not name:
            return bad_request('Judul materi wajib diisi.')
        content.name = name
    if 'description' in request.data:
        content.description = request.data.get('description', '-')
    if 'video_url' in request.data:
        content.video_url = request.data.get('video_url') or None
    if 'order' in request.data:
        try:
            content.order = int(request.data.get('order') or 0)
        except (TypeError, ValueError):
            return bad_request('Urutan harus berupa angka.')
    uploaded = request.FILES.get('file_attachment')
    upload_error = validate_upload(uploaded)
    if upload_error:
        return bad_request(upload_error)
    if uploaded:
        content.file_attachment = uploaded
    if str(request.data.get('remove_file', '')).lower() in ('1', 'true', 'yes'):
        content.file_attachment = None
    content.save()
    return Response({'content': content_to_dict(content)})


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def comment_detail(request, pk):
    comment = get_object_or_404(
        Comment.objects.select_related(
            'content_id__course_id', 'member_id__user_id', 'author'
        ),
        pk=pk,
    )
    course = comment.content_id.course_id
    if not course_access(request.user, course):
        return forbidden()
    owner_id = comment.author_id or (
        comment.member_id.user_id_id if comment.member_id else None
    )
    is_owner = owner_id == request.user.id
    if not is_owner and not can_manage_course(request.user, course):
        return forbidden('Hanya penulis atau dosen yang bisa mengubah komentar.')
    if request.method == 'DELETE':
        comment.delete()
        return Response(status=204)
    body = (request.data.get('comment') or '').strip()
    if not body:
        return bad_request('Komentar tidak boleh kosong.')
    comment.comment = body
    comment.save()
    return Response({'comment': comment_to_dict(comment)})


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def content_comments(request, pk):
    content = get_object_or_404(
        CourseContent.objects.select_related('course_id'), pk=pk
    )
    access = course_access(request.user, content.course_id)
    if not access:
        return forbidden()

    if request.method == 'GET':
        comments = content.comments.select_related(
            'member_id__user_id', 'author'
        )
        return Response({'comments': [comment_to_dict(c) for c in comments]})

    body = (request.data.get('comment') or '').strip()
    if not body:
        return bad_request('Komentar tidak boleh kosong.')
    member = member_of(request.user, content.course_id)
    if member:
        comment = Comment.objects.create(
            content_id=content, member_id=member, comment=body
        )
    elif can_manage_course(request.user, content.course_id):
        # Dosen/admin bisa ikut berdiskusi tanpa harus menjadi peserta.
        comment = Comment.objects.create(
            content_id=content, author=request.user, comment=body
        )
    else:
        return forbidden('Hanya peserta mata kuliah yang bisa berkomentar.')
    return Response({'comment': comment_to_dict(comment)}, status=201)


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def course_announcements(request, pk):
    course = get_course_or_404(pk)
    access = course_access(request.user, course)
    if not access:
        return forbidden()

    if request.method == 'GET':
        return Response({
            'announcements': [
                announcement_to_dict(a)
                for a in course.announcements.select_related('author')
            ]
        })

    if not can_manage_course(request.user, course):
        return forbidden('Hanya dosen pengampu yang bisa membuat pengumuman.')
    title = (request.data.get('title') or '').strip()
    body = (request.data.get('body') or '').strip()
    if not title or not body:
        return bad_request('Judul dan isi pengumuman wajib diisi.')
    announcement = Announcement.objects.create(
        course=course, author=request.user, title=title, body=body
    )
    notify_users(
        course_member_users(course),
        actor=request.user,
        course=course,
        kind='announcement',
        title=f'Pengumuman: {announcement.title}',
        message=body[:200],
        url=f'/admin/courses/{course.id}?tab=ringkasan',
    )
    return Response({'announcement': announcement_to_dict(announcement)}, status=201)


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def announcement_detail(request, pk):
    announcement = get_object_or_404(
        Announcement.objects.select_related('course', 'author'), pk=pk
    )
    if not course_access(request.user, announcement.course):
        return forbidden()
    if request.method == 'GET':
        return Response({'announcement': announcement_to_dict(announcement)})
    if not can_manage_course(request.user, announcement.course):
        return forbidden('Hanya dosen pengampu yang bisa mengubah pengumuman.')
    if request.method == 'DELETE':
        announcement.delete()
        return Response(status=204)
    if 'title' in request.data:
        title = (request.data.get('title') or '').strip()
        if not title:
            return bad_request('Judul pengumuman wajib diisi.')
        announcement.title = title
    if 'body' in request.data:
        body = (request.data.get('body') or '').strip()
        if not body:
            return bad_request('Isi pengumuman wajib diisi.')
        announcement.body = body
    announcement.save()
    return Response({'announcement': announcement_to_dict(announcement)})
