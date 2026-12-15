"""Compatibility facade untuk helper API.

Implementasi utama sekarang berada di ``core.api.serializers`` dan
``core.api.services``. Modul ini mempertahankan import lama agar tetap
kompatibel.
"""
from .api.serializers.assignments import assignment_to_dict, submission_to_dict
from .api.serializers.attendance import (
    ATTENDANCE_STATUS_KEYS,
    ATTENDANCE_STATUS_LABELS,
    attendance_session_to_dict,
    attendance_student_summary,
)
from .api.serializers.common import clock, iso
from .api.serializers.contents import (
    announcement_to_dict,
    comment_to_dict,
    content_to_dict,
)
from .api.serializers.courses import course_to_dict
from .api.serializers.forum import forum_topic_to_dict
from .api.serializers.notifications import notification_to_dict
from .api.serializers.quizzes import question_to_dict, quiz_to_dict
from .api.serializers.users import ROLE_LABELS, full_name, role_of, user_to_dict
from .api.services.attendance import attendance_window, sync_attendance_session
from .api.services.grading import gradebook
from .api.services.notifications import course_member_users, notify_users
from .api.services.permissions import can_manage_course, course_access, member_of


__all__ = [
    'ROLE_LABELS',
    'full_name',
    'role_of',
    'user_to_dict',
    'course_access',
    'member_of',
    'can_manage_course',
    'iso',
    'clock',
    'notify_users',
    'course_member_users',
    'notification_to_dict',
    'comment_to_dict',
    'content_to_dict',
    'announcement_to_dict',
    'submission_to_dict',
    'assignment_to_dict',
    'question_to_dict',
    'quiz_to_dict',
    'forum_topic_to_dict',
    'course_to_dict',
    'gradebook',
    'ATTENDANCE_STATUS_KEYS',
    'ATTENDANCE_STATUS_LABELS',
    'attendance_window',
    'sync_attendance_session',
    'attendance_session_to_dict',
    'attendance_student_summary',
]
