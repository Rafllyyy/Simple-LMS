"""Serialisasi data pengguna dan role."""
from ...models import Profile


ROLE_LABELS = {
    'admin': 'Admin',
    'dosen': 'Dosen',
    'mahasiswa': 'Mahasiswa',
}


def full_name(user):
    if not user:
        return ''
    return f"{user.first_name} {user.last_name}".strip() or user.username


def role_of(user):
    """Role efektif user: admin > dosen > mahasiswa."""
    if not user or not user.is_authenticated:
        return None
    if user.is_superuser or user.is_staff:
        return 'admin'
    try:
        return user.profile.role
    except Profile.DoesNotExist:
        pass
    if user.courses.exists():
        return 'dosen'
    return 'mahasiswa'


def user_to_dict(user, public=False):
    role = role_of(user)
    try:
        profile = user.profile
        nim_nip = profile.nim_nip
    except Profile.DoesNotExist:
        nim_nip = ''
    data = {
        'id': user.id,
        'username': user.username,
        'fullname': full_name(user),
        'role': role,
        'role_label': ROLE_LABELS.get(role, role),
    }
    if not public:
        data['email'] = user.email
        data['nim_nip'] = nim_nip
    return data
