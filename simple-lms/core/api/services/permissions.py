"""Helper akses dan peran pengguna terhadap mata kuliah."""
from ...models import CourseMember
from ..serializers.users import role_of


def course_access(user, course):
    """Kembalikan 'admin'/'dosen'/'mahasiswa' bila boleh akses, else None."""
    role = role_of(user)
    if role == 'admin':
        return 'admin'
    if course.teacher_id == user.id:
        return 'dosen'
    if CourseMember.objects.filter(course_id=course, user_id=user).exists():
        return 'mahasiswa'
    return None


def member_of(user, course):
    return CourseMember.objects.filter(course_id=course, user_id=user).first()


def can_manage_course(user, course):
    return role_of(user) == 'admin' or course.teacher_id == user.id
