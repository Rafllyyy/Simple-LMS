from django.contrib import admin

from .models import (
    Announcement,
    Assignment,
    AttendanceRecord,
    AttendanceSession,
    Comment,
    Course,
    CourseContent,
    CourseMember,
    ForumPost,
    ForumTopic,
    Notification,
    Profile,
    Question,
    Quiz,
    QuizAttempt,
    Submission,
)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'role', 'nim_nip', 'created_at')
    list_filter = ('role',)
    search_fields = ('user__username', 'user__email', 'nim_nip')


@admin.register(Course)
class CourseAdmin(admin.ModelAdmin):
    list_display = ('id', 'code', 'name', 'price', 'teacher', 'is_active', 'created_at')
    search_fields = ('name', 'code', 'description')
    list_filter = ('price', 'is_active', 'created_at')


@admin.register(CourseMember)
class CourseMemberAdmin(admin.ModelAdmin):
    list_display = ('id', 'course_id', 'user_id', 'roles', 'created_at')
    list_filter = ('roles', 'created_at')
    search_fields = ('course_id__name', 'user_id__username')


@admin.register(CourseContent)
class CourseContentAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'course_id', 'parent_id', 'order', 'created_at')
    search_fields = ('name', 'description')
    list_filter = ('course_id', 'created_at')


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'content_id', 'member_id', 'created_at')
    search_fields = ('comment',)
    list_filter = ('created_at',)


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'course', 'author', 'created_at')
    search_fields = ('title', 'body')
    list_filter = ('course', 'created_at')


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'course', 'due_date', 'max_score', 'created_at')
    search_fields = ('title', 'description')
    list_filter = ('course', 'due_date', 'created_at')


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ('id', 'assignment', 'member', 'score', 'submitted_at', 'graded_at')
    list_filter = ('assignment__course', 'score', 'submitted_at')
    search_fields = ('assignment__title', 'member__user_id__username')


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'course', 'duration_minutes', 'is_published', 'created_at')
    list_filter = ('course', 'is_published', 'created_at')


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ('id', 'quiz', 'text', 'correct_option', 'points')
    list_filter = ('quiz',)


@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('id', 'quiz', 'member', 'score', 'submitted_at')
    list_filter = ('quiz', 'submitted_at')


@admin.register(ForumTopic)
class ForumTopicAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'course', 'author', 'created_at')
    search_fields = ('title', 'body')
    list_filter = ('course', 'created_at')


@admin.register(ForumPost)
class ForumPostAdmin(admin.ModelAdmin):
    list_display = ('id', 'topic', 'author', 'created_at')
    search_fields = ('body',)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'recipient', 'kind', 'title', 'course', 'is_read', 'created_at'
    )
    list_filter = ('kind', 'is_read', 'created_at')
    search_fields = ('recipient__username', 'title', 'message')


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'course', 'title', 'date', 'start_time', 'end_time',
        'is_open', 'created_by', 'created_at',
    )
    list_filter = ('course', 'date', 'is_open')
    search_fields = ('title', 'course__name', 'course__code')


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ('id', 'session', 'member', 'status', 'note', 'updated_at')
    list_filter = ('status', 'session__course')
    search_fields = ('session__title', 'member__user_id__username', 'note')
