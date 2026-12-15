"""Endpoint forum diskusi mata kuliah."""
from django.shortcuts import get_object_or_404

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ...models import ForumPost, ForumTopic
from ..helpers import bad_request, forbidden, get_course_or_404
from ..serializers.forum import forum_topic_to_dict
from ..serializers.users import user_to_dict
from ..services.notifications import notify_users
from ..services.permissions import can_manage_course, course_access


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def course_forum(request, pk):
    course = get_course_or_404(pk)
    access = course_access(request.user, course)
    if not access:
        return forbidden()

    if request.method == 'GET':
        return Response({
            'topics': [
                forum_topic_to_dict(t)
                for t in course.forum_topics.select_related('author')
            ]
        })

    title = (request.data.get('title') or '').strip()
    body = (request.data.get('body') or '').strip()
    if not title or not body:
        return bad_request('Judul dan isi topik wajib diisi.')
    topic = ForumTopic.objects.create(
        course=course, author=request.user, title=title, body=body
    )
    notify_users(
        [course.teacher],
        actor=request.user,
        course=course,
        kind='forum',
        title=f'Topik forum baru: {topic.title}',
        message=(
            f'{request.user.get_full_name() or request.user.username} membuat '
            f'topik di {course.name}.'
        ),
        url=f'/admin/courses/{course.id}?tab=forum',
    )
    return Response({'topic': forum_topic_to_dict(topic, detail=True)}, status=201)


@api_view(['GET', 'POST', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def forum_topic_detail(request, pk):
    topic = get_object_or_404(
        ForumTopic.objects.select_related('course', 'author'), pk=pk
    )
    if not course_access(request.user, topic.course):
        return forbidden()
    if request.method == 'GET':
        return Response({'topic': forum_topic_to_dict(topic, detail=True)})
    if request.method == 'POST':
        body = (request.data.get('body') or '').strip()
        if not body:
            return bad_request('Isi balasan wajib diisi.')
        post = ForumPost.objects.create(topic=topic, author=request.user, body=body)
        notify_users(
            [topic.author],
            actor=request.user,
            course=topic.course,
            kind='forum',
            title=f'Balasan baru: {topic.title}',
            message=body[:200],
            url=f'/admin/courses/{topic.course_id}?tab=forum',
        )
        return Response({
            'reply': {
                'id': post.id,
                'author': user_to_dict(post.author, public=True),
                'body': post.body,
                'created_at': post.created_at.isoformat(),
            }
        }, status=201)

    is_owner = topic.author_id == request.user.id
    if not is_owner and not can_manage_course(request.user, topic.course):
        return forbidden('Hanya penulis atau dosen yang bisa mengubah topik.')
    if request.method == 'DELETE':
        topic.delete()
        return Response(status=204)
    if 'title' in request.data:
        title = (request.data.get('title') or '').strip()
        if not title:
            return bad_request('Judul topik wajib diisi.')
        topic.title = title
    if 'body' in request.data:
        body = (request.data.get('body') or '').strip()
        if not body:
            return bad_request('Isi topik wajib diisi.')
        topic.body = body
    topic.save()
    return Response({'topic': forum_topic_to_dict(topic, detail=True)})


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def forum_reply(request, pk):
    topic = get_object_or_404(
        ForumTopic.objects.select_related('course', 'author'), pk=pk
    )
    if not course_access(request.user, topic.course):
        return forbidden()
    body = (request.data.get('body') or '').strip()
    if not body:
        return bad_request('Isi balasan wajib diisi.')
    post = ForumPost.objects.create(topic=topic, author=request.user, body=body)
    notify_users(
        [topic.author],
        actor=request.user,
        course=topic.course,
        kind='forum',
        title=f'Balasan baru: {topic.title}',
        message=body[:200],
        url=f'/admin/courses/{topic.course_id}?tab=forum',
    )
    return Response({
        'reply': {
            'id': post.id,
            'author': user_to_dict(post.author, public=True),
            'body': post.body,
            'created_at': post.created_at.isoformat(),
        }
    }, status=201)


@api_view(['PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def forum_post_detail(request, pk):
    post = get_object_or_404(
        ForumPost.objects.select_related('topic__course', 'author'), pk=pk
    )
    topic = post.topic
    if not course_access(request.user, topic.course):
        return forbidden()
    is_owner = post.author_id == request.user.id
    if not is_owner and not can_manage_course(request.user, topic.course):
        return forbidden('Hanya penulis atau dosen yang bisa mengubah balasan.')
    if request.method == 'DELETE':
        post.delete()
        return Response(status=204)
    body = (request.data.get('body') or '').strip()
    if not body:
        return bad_request('Isi balasan wajib diisi.')
    post.body = body
    post.save()
    return Response({
        'reply': {
            'id': post.id,
            'author': user_to_dict(post.author, public=True),
            'body': post.body,
            'created_at': post.created_at.isoformat(),
        }
    })
