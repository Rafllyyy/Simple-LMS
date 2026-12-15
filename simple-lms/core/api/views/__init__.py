"""Kumpulan endpoint REST API per domain."""
from .auth import (
    login,
    logout,
    change_password,
)
from .users import (
    me,
    user_list,
    user_detail,
)
from .notifications import (
    notification_list,
    notification_read,
    notifications_read_all,
    notification_detail,
)
from .courses import (
    course_list,
    course_detail,
    course_join,
    course_leave,
    course_participants,
    course_participant_detail,
    course_regenerate_code,
)
from .contents import (
    course_contents,
    content_detail,
    comment_detail,
    content_comments,
    course_announcements,
    announcement_detail,
)
from .assignments import (
    course_assignments,
    assignment_detail,
    assignment_submit,
    submission_grade,
)
from .quizzes import (
    create_questions,
    course_quizzes,
    quiz_detail,
    quiz_start,
    quiz_submit,
    quiz_questions,
    question_detail,
)
from .forum import (
    course_forum,
    forum_topic_detail,
    forum_reply,
    forum_post_detail,
)
from .grades import (
    course_grades,
    course_grades_export,
)
from .attendance import (
    _attendance_payload,
    _attendance_collection,
    _parse_session_times,
    course_attendance,
    attendance_detail,
    attendance_check_in,
    attendance_records,
)
from .system import (
    dashboard,
    health,
)


__all__ = [
    'login',
    'logout',
    'change_password',
    'me',
    'user_list',
    'user_detail',
    'notification_list',
    'notification_read',
    'notifications_read_all',
    'notification_detail',
    'course_list',
    'course_detail',
    'course_join',
    'course_leave',
    'course_participants',
    'course_participant_detail',
    'course_regenerate_code',
    'course_contents',
    'content_detail',
    'comment_detail',
    'content_comments',
    'course_announcements',
    'announcement_detail',
    'course_assignments',
    'assignment_detail',
    'assignment_submit',
    'submission_grade',
    'create_questions',
    'course_quizzes',
    'quiz_detail',
    'quiz_start',
    'quiz_submit',
    'quiz_questions',
    'question_detail',
    'course_forum',
    'forum_topic_detail',
    'forum_reply',
    'forum_post_detail',
    'course_grades',
    'course_grades_export',
    '_attendance_payload',
    '_attendance_collection',
    '_parse_session_times',
    'course_attendance',
    'attendance_detail',
    'attendance_check_in',
    'attendance_records',
    'dashboard',
    'health',
]
