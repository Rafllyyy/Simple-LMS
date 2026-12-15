"""Operasi pembuatan notifikasi in-app."""
from ...models import Notification


def notify_users(
    users,
    *,
    actor=None,
    course=None,
    kind='system',
    title,
    message='',
    url='',
):
    """Buat notifikasi untuk banyak user sekaligus (tanpa duplikat/pemicu)."""
    actor_id = getattr(actor, 'id', None)
    recipients = {}
    for user in users:
        if not user or not getattr(user, 'id', None):
            continue
        if user.id == actor_id or user.id in recipients:
            continue
        recipients[user.id] = user
    if not recipients:
        return 0
    Notification.objects.bulk_create([
        Notification(
            recipient=user,
            actor=actor,
            course=course,
            kind=kind,
            title=title,
            message=message,
            url=url,
        )
        for user in recipients.values()
    ])
    return len(recipients)


def course_member_users(course):
    return [
        member.user_id
        for member in course.coursemember.select_related('user_id')
    ]
