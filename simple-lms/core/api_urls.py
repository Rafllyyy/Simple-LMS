from django.urls import path

from . import api_views

urlpatterns = [
    # Auth
    path('auth/login/', api_views.login, name='api_login'),
    path('auth/logout/', api_views.logout, name='api_logout'),
    path('auth/change-password/', api_views.change_password, name='api_change_password'),
    path('health/', api_views.health, name='api_health'),
    path('me/', api_views.me, name='api_me'),
    path('users/', api_views.user_list, name='api_users'),
    path('users/<int:pk>/', api_views.user_detail, name='api_user_detail'),

    # Notifikasi
    path('notifications/', api_views.notification_list, name='api_notifications'),
    path(
        'notifications/read-all/',
        api_views.notifications_read_all,
        name='api_notifications_read_all',
    ),
    path(
        'notifications/<int:pk>/read/',
        api_views.notification_read,
        name='api_notification_read',
    ),
    path(
        'notifications/<int:pk>/',
        api_views.notification_detail,
        name='api_notification_detail',
    ),

    # Dashboard & courses
    path('dashboard/', api_views.dashboard, name='api_dashboard'),
    path('courses/', api_views.course_list, name='api_courses'),
    path('courses/join/', api_views.course_join, name='api_course_join'),
    path('courses/<int:pk>/', api_views.course_detail, name='api_course_detail'),
    path('courses/<int:pk>/leave/', api_views.course_leave, name='api_course_leave'),
    path(
        'courses/<int:pk>/participants/',
        api_views.course_participants,
        name='api_course_participants',
    ),
    path(
        'courses/<int:pk>/participants/<int:member_pk>/',
        api_views.course_participant_detail,
        name='api_course_participant_detail',
    ),
    path(
        'courses/<int:pk>/regenerate-code/',
        api_views.course_regenerate_code,
        name='api_course_regenerate_code',
    ),

    # Materi
    path('courses/<int:pk>/contents/', api_views.course_contents, name='api_course_contents'),
    path('contents/<int:pk>/', api_views.content_detail, name='api_content_detail'),
    path('contents/<int:pk>/comments/', api_views.content_comments, name='api_content_comments'),
    path('comments/<int:pk>/', api_views.comment_detail, name='api_comment_detail'),

    # Pengumuman
    path('courses/<int:pk>/announcements/', api_views.course_announcements, name='api_course_announcements'),
    path('announcements/<int:pk>/', api_views.announcement_detail, name='api_announcement_detail'),

    # Tugas
    path('courses/<int:pk>/assignments/', api_views.course_assignments, name='api_course_assignments'),
    path('assignments/<int:pk>/', api_views.assignment_detail, name='api_assignment_detail'),
    path('assignments/<int:pk>/submit/', api_views.assignment_submit, name='api_assignment_submit'),
    path('submissions/<int:pk>/grade/', api_views.submission_grade, name='api_submission_grade'),

    # Kuis
    path('courses/<int:pk>/quizzes/', api_views.course_quizzes, name='api_course_quizzes'),
    path('quizzes/<int:pk>/', api_views.quiz_detail, name='api_quiz_detail'),
    path('quizzes/<int:pk>/start/', api_views.quiz_start, name='api_quiz_start'),
    path('quizzes/<int:pk>/submit/', api_views.quiz_submit, name='api_quiz_submit'),
    path('quizzes/<int:pk>/questions/', api_views.quiz_questions, name='api_quiz_questions'),
    path('questions/<int:pk>/', api_views.question_detail, name='api_question_detail'),

    # Forum
    path('courses/<int:pk>/forum/', api_views.course_forum, name='api_course_forum'),
    path('forum/<int:pk>/', api_views.forum_topic_detail, name='api_forum_topic'),
    path('forum/<int:pk>/reply/', api_views.forum_reply, name='api_forum_reply'),
    path('forum-posts/<int:pk>/', api_views.forum_post_detail, name='api_forum_post_detail'),

    # Nilai
    path('courses/<int:pk>/grades/', api_views.course_grades, name='api_course_grades'),
    path(
        'courses/<int:pk>/grades/export/',
        api_views.course_grades_export,
        name='api_course_grades_export',
    ),

    # Presensi
    path(
        'courses/<int:pk>/attendance/',
        api_views.course_attendance,
        name='api_course_attendance',
    ),
    path(
        'attendance/<int:pk>/',
        api_views.attendance_detail,
        name='api_attendance_detail',
    ),
    path(
        'attendance/<int:pk>/check-in/',
        api_views.attendance_check_in,
        name='api_attendance_check_in',
    ),
    path(
        'attendance/<int:pk>/records/',
        api_views.attendance_records,
        name='api_attendance_records',
    ),
]
