"""Endpoint notifikasi in-app milik pengguna."""
from django.shortcuts import get_object_or_404

from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ...models import Notification
from ..serializers.notifications import notification_to_dict


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def notification_list(request):
    qs = request.user.notifications.select_related('actor', 'course')
    unread_only = (
        str(request.query_params.get('unread', '')).lower()
        in ('1', 'true', 'yes')
    )
    if unread_only:
        qs = qs.filter(is_read=False)
    try:
        limit = min(max(int(request.query_params.get('limit', 50)), 1), 100)
    except (TypeError, ValueError):
        limit = 50
    notifications = qs[:limit]
    return Response({
        'notifications': [
            notification_to_dict(n) for n in notifications
        ],
        'unread_count': request.user.notifications.filter(
            is_read=False
        ).count(),
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def notification_read(request, pk):
    notification = get_object_or_404(
        Notification, pk=pk, recipient=request.user
    )
    if not notification.is_read:
        notification.is_read = True
        notification.save(update_fields=['is_read'])
    return Response({
        'notification': notification_to_dict(notification),
        'unread_count': request.user.notifications.filter(
            is_read=False
        ).count(),
    })


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def notifications_read_all(request):
    updated = request.user.notifications.filter(is_read=False).update(
        is_read=True
    )
    return Response({'updated': updated, 'unread_count': 0})


@api_view(['DELETE'])
@permission_classes([IsAuthenticated])
def notification_detail(request, pk):
    notification = get_object_or_404(
        Notification, pk=pk, recipient=request.user
    )
    notification.delete()
    return Response(status=status.HTTP_204_NO_CONTENT)
