"""Endpoint profil pengguna dan manajemen pengguna oleh admin."""
from django.contrib.auth.models import User
from django.db.models import Q

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from ...models import Course, Profile
from ..helpers import (
    apply_user_payload,
    bad_request,
    forbidden,
    get_user_or_404,
)
from ..serializers.users import role_of, user_to_dict


@api_view(['GET', 'PATCH'])
@permission_classes([IsAuthenticated])
def me(request):
    if request.method == 'PATCH':
        error = apply_user_payload(request.user, request.data)
        if error:
            return bad_request(error)
        request.user.save()
        request.user.refresh_from_db()
    return Response({'user': user_to_dict(request.user)})


@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def user_list(request):
    """Daftar/penambahan pengguna untuk admin."""
    if role_of(request.user) != 'admin':
        return forbidden('Hanya admin yang bisa mengelola pengguna.')

    if request.method == 'POST':
        username = (request.data.get('username') or '').strip()
        password = request.data.get('password') or ''
        if not username:
            return bad_request('Username wajib diisi.')
        if not password:
            return bad_request('Password wajib diisi.')
        if User.objects.filter(username__iexact=username).exists():
            return bad_request('Username sudah dipakai.')
        role = request.data.get('role') or 'mahasiswa'
        valid_roles = {choice[0] for choice in Profile._meta.get_field('role').choices}
        if role not in valid_roles:
            return bad_request('Role tidak valid.')
        user = User(username=username)
        user.set_unusable_password()
        user.save()
        error = apply_user_payload(user, request.data)
        if error:
            user.delete()
            return bad_request(error)
        user.save()
        user.refresh_from_db()
        return Response({'user': user_to_dict(user)}, status=201)

    qs = User.objects.select_related('profile').order_by('username')
    role = (request.query_params.get('role') or '').strip()
    if role in ('admin', 'dosen', 'mahasiswa'):
        qs = qs.filter(profile__role=role)
    q = (request.query_params.get('q') or '').strip()
    if q:
        qs = qs.filter(
            Q(username__icontains=q)
            | Q(first_name__icontains=q)
            | Q(last_name__icontains=q)
            | Q(email__icontains=q)
        )
    include_inactive = (
        str(request.query_params.get('include_inactive', '')).lower()
        in ('1', 'true', 'yes')
    )
    if not include_inactive:
        qs = qs.filter(is_active=True)
    return Response({'users': [user_to_dict(u) for u in qs]})


@api_view(['GET', 'PATCH', 'DELETE'])
@permission_classes([IsAuthenticated])
def user_detail(request, pk):
    if role_of(request.user) != 'admin':
        return forbidden('Hanya admin yang bisa mengelola pengguna.')
    user = get_user_or_404(pk)

    if request.method == 'GET':
        return Response({'user': user_to_dict(user)})

    if request.method == 'DELETE':
        if user.pk == request.user.pk:
            return bad_request('Kamu tidak bisa menghapus akun sendiri.')
        if Course.objects.filter(teacher=user).exists():
            return bad_request(
                'Pengguna masih mengampu mata kuliah. Pindahkan dulu mata kuliahnya.'
            )
        user.delete()
        return Response(status=204)

    error = apply_user_payload(user, request.data)
    if error:
        return bad_request(error)
    user.save()
    user.refresh_from_db()
    return Response({'user': user_to_dict(user)})
