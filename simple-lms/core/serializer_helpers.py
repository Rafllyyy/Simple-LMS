def course_to_dict(course):
    """Mengubah instance Course menjadi dictionary serializable untuk JSON."""
    return {
        'id': course.id,
        'name': course.name,
        'description': course.description,
        'price': course.price,
        'member_count': getattr(course, 'member_count', None),
        'teacher': {
            'id': course.teacher.id,
            'username': course.teacher.username,
            'email': course.teacher.email,
            'fullname': f"{course.teacher.first_name} {course.teacher.last_name}".strip() or course.teacher.username
        } if getattr(course, 'teacher', None) else None
    }

