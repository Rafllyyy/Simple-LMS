from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib.auth.models import User
from django.db.models import Max, Min, Avg, Count, Q
from django.views.decorators.csrf import csrf_exempt
import json

from .models import Course, CourseMember, CourseContent, Comment
from .serializer_helpers import course_to_dict

def core(request):
    """Halaman beranda e-LMS."""
    return render(request, "core/home.html")

def statistik(request):
    """Halaman statistik statis."""
    return render(request, "core/statistik.html")

def statistik_from_api(request):
    """Halaman statistik dinamis berbasis fetch API /course-stat/."""
    return render(request, "core/statistik_from_api.html")

@csrf_exempt
def insert_user(request):
    """Menambahkan user baru (GET: form & daftar user, POST: simpan user)."""
    message = ""
    if request.method == "POST":
        username = request.POST.get('username')
        email = request.POST.get('email', '')
        password = request.POST.get('password', '12345')
        if username:
            if not User.objects.filter(username=username).exists():
                User.objects.create_user(username=username, email=email, password=password)
                message = f"User '{username}' berhasil ditambahkan!"
            else:
                message = f"User '{username}' sudah ada."
        else:
            message = "Username wajib diisi."

    users = User.objects.all().order_by('-id')[:20]
    html = f"""
    <!doctype html>
    <html lang="id">
    <head>
        <meta charset="utf-8">
        <title>Insert User • Simple LMS</title>
        <style>
            body {{ font-family: sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; }}
            input, button {{ padding: 8px 12px; margin: 6px 0; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background: #f4f4f4; }}
            .msg {{ padding: 10px; background: #e0f2fe; color: #0369a1; border-radius: 6px; }}
            a {{ color: #2563eb; text-decoration: none; }}
        </style>
    </head>
    <body>
        <p><a href="/">← Kembali ke Home</a></p>
        <h2>Tambah User Baru</h2>
        {f'<div class="msg">{message}</div>' if message else ''}
        <form method="POST">
            <div><label>Username: <input type="text" name="username" required></label></div>
            <div><label>Email: <input type="email" name="email"></label></div>
            <div><label>Password: <input type="password" name="password" value="12345"></label></div>
            <button type="submit">Simpan User</button>
        </form>
        <h3>Daftar User Terbaru</h3>
        <table>
            <tr><th>ID</th><th>Username</th><th>Email</th><th>Staff</th></tr>
            {''.join([f"<tr><td>{u.id}</td><td>{u.username}</td><td>{u.email}</td><td>{u.is_staff}</td></tr>" for u in users])}
        </table>
    </body>
    </html>
    """
    return HttpResponse(html)

@csrf_exempt
def insert_course(request):
    """Menambahkan mata kuliah baru (GET: form & daftar, POST: simpan)."""
    message = ""
    if request.method == "POST":
        name = request.POST.get('name')
        description = request.POST.get('description', '-')
        price = request.POST.get('price', 10000)
        teacher_id = request.POST.get('teacher_id')
        if name and teacher_id:
            try:
                teacher = User.objects.get(pk=int(teacher_id))
                Course.objects.create(name=name, description=description, price=int(price), teacher=teacher)
                message = f"Course '{name}' berhasil dibuat!"
            except User.DoesNotExist:
                message = f"Pengajar dengan ID {teacher_id} tidak ditemukan."
            except Exception as e:
                message = f"Error: {e}"
        else:
            message = "Nama mata kuliah dan ID pengajar wajib diisi."

    courses = Course.objects.select_related('teacher').all()[:20]
    users = User.objects.all()
    user_options = "".join([f"<option value='{u.id}'>{u.username} (ID: {u.id})</option>" for u in users])

    html = f"""
    <!doctype html>
    <html lang="id">
    <head>
        <meta charset="utf-8">
        <title>Insert Course • Simple LMS</title>
        <style>
            body {{ font-family: sans-serif; max-width: 800px; margin: 40px auto; padding: 20px; }}
            input, select, textarea, button {{ padding: 8px 12px; margin: 6px 0; width: 100%; box-sizing: border-box; }}
            table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
            th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
            th {{ background: #f4f4f4; }}
            .msg {{ padding: 10px; background: #e0f2fe; color: #0369a1; border-radius: 6px; }}
            a {{ color: #2563eb; text-decoration: none; }}
        </style>
    </head>
    <body>
        <p><a href="/">← Kembali ke Home</a></p>
        <h2>Tambah Mata Kuliah Baru</h2>
        {f'<div class="msg">{message}</div>' if message else ''}
        <form method="POST">
            <div><label>Nama Mata Kuliah: <input type="text" name="name" required></label></div>
            <div><label>Deskripsi: <textarea name="description" rows="3"></textarea></label></div>
            <div><label>Harga (Rp): <input type="number" name="price" value="25000" required></label></div>
            <div><label>Pengajar (Teacher): <select name="teacher_id" required>{user_options}</select></label></div>
            <button type="submit" style="width: auto; margin-top: 10px;">Simpan Mata Kuliah</button>
        </form>
        <h3>Daftar Mata Kuliah Terbaru</h3>
        <table>
            <tr><th>ID</th><th>Nama</th><th>Harga</th><th>Pengajar</th></tr>
            {''.join([f"<tr><td>{c.id}</td><td>{c.name}</td><td>Rp {c.price:,}</td><td>{c.teacher.username}</td></tr>" for c in courses])}
        </table>
    </body>
    </html>
    """
    return HttpResponse(html)

def user_list(request):
    """Menampilkan daftar user dalam HTML sederhana."""
    myusers = User.objects.all().values('id', 'username', 'email', 'is_staff')
    rows = "".join([f"<li>ID {u['id']}: <strong>{u['username']}</strong> ({u['email']})</li>" for u in myusers])
    return HttpResponse(f"<h2>Daftar Semua User</h2><ul>{rows}</ul><p><a href='/'>← Home</a></p>")

def user_json(request):
    """Mengembalikan daftar semua user dalam format JSON."""
    users = list(User.objects.values('id', 'username', 'email', 'first_name', 'last_name', 'is_staff'))
    return JsonResponse({'total': len(users), 'users': users}, safe=False)

def user_detail(request, pk):
    """Detail satu user berdasarkan ID (JSON)."""
    user = get_object_or_404(User, pk=pk)
    data = {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'first_name': user.first_name,
        'last_name': user.last_name,
        'is_staff': user.is_staff,
        'is_superuser': user.is_superuser,
        'date_joined': user.date_joined.isoformat(),
    }
    return JsonResponse(data)

def search_user(request):
    """Mencari user berdasarkan parameter ?q=keyword (JSON)."""
    query = request.GET.get('q', '').strip()
    if query:
        users = User.objects.filter(
            Q(username__icontains=query) | Q(email__icontains=query)
        ).values('id', 'username', 'email')
    else:
        users = User.objects.none()
    return JsonResponse({'query': query, 'results': list(users)}, safe=False)

@csrf_exempt
def update_user(request, pk):
    """Mengupdate data user (POST)."""
    user = get_object_or_404(User, pk=pk)
    if request.method == "POST":
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        if email:
            user.email = email
        if first_name is not None:
            user.first_name = first_name
        if last_name is not None:
            user.last_name = last_name
        user.save()
        return JsonResponse({'status': 'success', 'message': f'User {pk} berhasil diupdate'})
    return JsonResponse({'status': 'error', 'message': 'Hanya menerima method POST'}, status=405)

@csrf_exempt
def delete_user(request, pk):
    """Menghapus satu user jika bukan superuser (POST)."""
    if request.method != "POST":
        return JsonResponse({'status': 'error', 'message': 'Hanya menerima method POST'}, status=405)
    user = get_object_or_404(User, pk=pk)
    if user.is_superuser:
        return JsonResponse({'status': 'error', 'message': 'Superuser tidak boleh dihapus'}, status=400)
    user_name = user.username
    user.delete()
    return JsonResponse({'status': 'success', 'message': f'User {user_name} (ID: {pk}) berhasil dihapus'})

@csrf_exempt
def delete_all_courses(request):
    """Menghapus semua course (POST)."""
    if request.method != "POST":
        return JsonResponse({'status': 'error', 'message': 'Hanya menerima method POST'}, status=405)
    count, _ = Course.objects.all().delete()
    return JsonResponse({'status': 'success', 'deleted_count': count})

@csrf_exempt
def delete_users_except(request, pk):
    """Menghapus semua user non-superuser kecuali user dengan ID pk (POST)."""
    if request.method != "POST":
        return JsonResponse({'status': 'error', 'message': 'Hanya menerima method POST'}, status=405)
    deleted, _ = User.objects.filter(is_superuser=False).exclude(pk=pk).delete()
    return JsonResponse({'status': 'success', 'deleted_count': deleted})

# ==========================================
# RELATIONAL QUERIES & OPTIMISASI ORM
# ==========================================

def allCourse(request):
    """
    Menampilkan semua course beserta data teacher.
    OPTIMISASI: Menggunakan select_related('teacher') untuk menghindari N+1 query problem.
    """
    all_courses = Course.objects.select_related('teacher').all()
    result = []
    for course in all_courses:
        record = {
            'id': course.id,
            'name': course.name,
            'description': course.description,
            'price': course.price,
            'teacher': {
                'id': course.teacher.id,
                'username': course.teacher.username,
                'email': course.teacher.email,
                'fullname': f"{course.teacher.first_name} {course.teacher.last_name}".strip() or course.teacher.username
            }
        }
        result.append(record)
    return JsonResponse(result, safe=False)

def userCourses(request):
    """
    Menampilkan kursus yang diajar oleh user tertentu.
    Query param: ?user_id=... (default: user pertama yang memiliki course atau pk=2)
    """
    user_id = request.GET.get('user_id')
    if user_id:
        user = get_object_or_404(User, pk=int(user_id))
    else:
        # Cari user yang memiliki course atau fallback ke user pertama
        user = User.objects.filter(courses__isnull=False).first() or User.objects.first()

    if not user:
        return JsonResponse({'error': 'Tidak ada data user'}, status=404)

    courses = Course.objects.filter(teacher=user)
    course_data = [
        {
            'id': c.id,
            'name': c.name,
            'description': c.description,
            'price': c.price
        } for c in courses
    ]
    result = {
        'id': user.id,
        'username': user.username,
        'email': user.email,
        'fullname': f"{user.first_name} {user.last_name}".strip() or user.username,
        'courses': course_data
    }
    return JsonResponse(result, safe=False)

def courseStat(request):
    """
    Statistik agregasi kursus lengkap:
    - Min, max, avg price
    - Cheapest courses
    - Most expensive courses
    - Top 5 popular courses (annotated count of coursemember)
    - Top 5 unpopular courses
    Menggunakan dictionary serializable yang kompatibel dengan Chart.js di frontend.
    """
    courses = Course.objects.all()
    stats = courses.aggregate(
        max_price=Max('price'),
        min_price=Min('price'),
        avg_price=Avg('price')
    )

    cheapest_qs = Course.objects.filter(price=stats['min_price']).select_related('teacher') if stats['min_price'] is not None else Course.objects.none()
    expensive_qs = Course.objects.filter(price=stats['max_price']).select_related('teacher') if stats['max_price'] is not None else Course.objects.none()

    popular_qs = (
        Course.objects
        .annotate(member_count=Count('coursemember'))
        .order_by('-member_count')[:5]
    )
    unpopular_qs = (
        Course.objects
        .annotate(member_count=Count('coursemember'))
        .order_by('member_count')[:5]
    )

    result = {
        'course_count': courses.count(),
        'stats': {
            'max_price': stats['max_price'],
            'min_price': stats['min_price'],
            'avg_price': float(stats['avg_price']) if stats['avg_price'] else None,
        },
        'cheapest': [course_to_dict(c) for c in cheapest_qs],
        'expensive': [course_to_dict(c) for c in expensive_qs],
        'popular': [course_to_dict(c) for c in popular_qs],
        'unpopular': [course_to_dict(c) for c in unpopular_qs],
    }
    return JsonResponse(result, safe=False)

def userStatistics(request):
    """
    Statistik pengguna (Pertemuan 7):
    - Total non-admin users
    - Total users with / without courses
    - Average courses per user
    - Top user (paling banyak ikut course)
    - List user tanpa course
    """
    non_admin_users = User.objects.filter(is_staff=False, is_superuser=False)
    total_non_admin_users = non_admin_users.count()

    users_with_courses = User.objects.filter(coursemember__isnull=False).distinct()
    total_users_with_courses = users_with_courses.count()

    users_without_courses = non_admin_users.exclude(
        id__in=CourseMember.objects.values_list('user_id', flat=True)
    )
    total_users_without_courses = users_without_courses.count()

    avg_courses_per_user = (
        CourseMember.objects.values('user_id')
        .annotate(total=Count('course_id'))
        .aggregate(avg_courses=Avg('total'))['avg_courses'] or 0
    )

    top_user = (
        CourseMember.objects.values('user_id')
        .annotate(total=Count('course_id'))
        .order_by('-total')
        .first()
    )
    top_user_data = {}
    if top_user:
        top_user_instance = User.objects.get(id=top_user['user_id'])
        top_user_data = {
            "id": top_user_instance.id,
            "username": top_user_instance.username,
            "email": top_user_instance.email,
            "total_courses": top_user['total']
        }

    users_no_courses_list = list(users_without_courses.values('id', 'username', 'email'))

    result = {
        "total_non_admin_users": total_non_admin_users,
        "total_users_with_courses": total_users_with_courses,
        "total_users_without_courses": total_users_without_courses,
        "average_courses_per_user": float(avg_courses_per_user),
        "top_user": top_user_data,
        "users_no_courses": users_no_courses_list,
    }
    return JsonResponse(result, safe=False)

def courseMemberStat(request):
    """
    Filter course yang mengandung kata 'python' (atau semua jika tidak ada yang cocok)
    dan annotate jumlah member-nya.
    """
    courses = Course.objects.filter(description__icontains='python').annotate(member_num=Count('coursemember'))
    if not courses.exists():
        courses = Course.objects.annotate(member_num=Count('coursemember'))

    course_data = [
        {
            'id': c.id,
            'name': c.name,
            'price': c.price,
            'member_count': c.member_num
        } for c in courses
    ]
    return JsonResponse({'data_count': len(course_data), 'data': course_data})

