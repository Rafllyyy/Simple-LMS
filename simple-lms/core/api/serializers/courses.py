"""Serialisasi mata kuliah."""
from .common import iso
from .users import user_to_dict


def course_to_dict(course, user, access):
    def count(attr, manager):
        value = getattr(course, attr, None)
        return value if value is not None else manager.count()

    data = {
        'id': course.id,
        'code': course.code,
        'name': course.name,
        'description': course.description,
        'price': course.price,
        'image_url': course.image.url if course.image else None,
        'teacher': user_to_dict(course.teacher),
        'role': access,
        'member_count': count('member_count', course.coursemember),
        'content_count': count('content_count', course.contents),
        'assignment_count': count('assignment_count', course.assignments),
        'quiz_count': count('quiz_count', course.quizzes),
        'announcement_count': count('announcement_count', course.announcements),
        'forum_count': count('forum_count', course.forum_topics),
        'created_at': iso(course.created_at),
    }
    return data
