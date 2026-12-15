"""Serialisasi notifikasi in-app."""
from .common import iso
from .users import user_to_dict


def notification_to_dict(notification):
    return {
        'id': notification.id,
        'kind': notification.kind,
        'kind_label': notification.get_kind_display(),
        'title': notification.title,
        'message': notification.message,
        'url': notification.url,
        'is_read': notification.is_read,
        'created_at': iso(notification.created_at),
        'actor': (
            user_to_dict(notification.actor, public=True)
            if notification.actor
            else None
        ),
        'course': (
            {'id': notification.course_id, 'name': notification.course.name}
            if notification.course
            else None
        ),
    }
