#!/usr/bin/env python
"""
Skrip importer CSV untuk Simple LMS.
Dapat dijalankan langsung di host atau via container Docker:
docker compose exec web python importer.py
"""
import os
import sys
import csv

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from django.contrib.auth.models import User
from core.models import Course, CourseMember

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def import_users():
    csv_path = os.path.join(BASE_DIR, 'csv_data', 'user-data.csv')
    print(f"--> Membaca {csv_path}...")
    if not os.path.exists(csv_path):
        print(f"File {csv_path} tidak ditemukan!")
        return

    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        created = 0
        for num, row in enumerate(reader):
            username = row['username'].strip()
            if not User.objects.filter(username=username).exists():
                try:
                    User.objects.create_user(
                        id=num + 2,
                        username=username,
                        password=row['password'].strip(),
                        email=row['email'].strip()
                    )
                    created += 1
                    print(f"    [+] User dibuat: {username} (ID: {num + 2})")
                except Exception as e:
                    # Bila id sudah dipakai, create_user tanpa custom id
                    u = User.objects.create_user(
                        username=username,
                        password=row['password'].strip(),
                        email=row['email'].strip()
                    )
                    created += 1
                    print(f"    [+] User dibuat (auto-id): {username} (ID: {u.id})")
            else:
                print(f"    [-] User sudah ada: {username}")
        print(f"Total user baru ditambahkan: {created}")

def import_courses():
    csv_path = os.path.join(BASE_DIR, 'csv_data', 'course-data.csv')
    print(f"--> Membaca {csv_path}...")
    if not os.path.exists(csv_path):
        print(f"File {csv_path} tidak ditemukan!")
        return

    # Pastikan minimal ada 1 user untuk fallback teacher
    default_teacher = User.objects.first()
    if not default_teacher:
        default_teacher = User.objects.create_user(username='admin_lms', email='admin@lms.local', password='password123')

    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        created = 0
        for num, row in enumerate(reader):
            name = row['name'].strip()
            if not Course.objects.filter(name=name).exists():
                teacher_pk = int(row['teacher'].strip())
                try:
                    teacher = User.objects.get(pk=teacher_pk)
                except User.DoesNotExist:
                    teacher = default_teacher

                Course.objects.create(
                    id=num + 1,
                    name=name,
                    description=row['description'].strip(),
                    price=int(row['price'].strip()),
                    teacher=teacher
                )
                created += 1
                print(f"    [+] Course dibuat: {name} (Rp {row['price']})")
            else:
                print(f"    [-] Course sudah ada: {name}")
        print(f"Total course baru ditambahkan: {created}")

def import_members():
    csv_path = os.path.join(BASE_DIR, 'csv_data', 'member-data.csv')
    print(f"--> Membaca {csv_path}...")
    if not os.path.exists(csv_path):
        print(f"File {csv_path} tidak ditemukan!")
        return

    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        created = 0
        for num, row in enumerate(reader):
            c_id = int(row['course_id'].strip())
            u_id = int(row['user_id'].strip())
            try:
                course = Course.objects.get(pk=c_id)
                user = User.objects.get(pk=u_id)
                if not CourseMember.objects.filter(course_id=course, user_id=user).exists():
                    CourseMember.objects.create(
                        id=num + 1,
                        course_id=course,
                        user_id=user,
                        roles=row['roles'].strip()
                    )
                    created += 1
                    print(f"    [+] Member ditambahkan: Course {c_id} <-> User {u_id}")
                else:
                    print(f"    [-] Member sudah terdaftar: Course {c_id} <-> User {u_id}")
            except Course.DoesNotExist:
                print(f"    [!] Course ID {c_id} belum ada di database, skip member.")
            except User.DoesNotExist:
                print(f"    [!] User ID {u_id} belum ada di database, skip member.")
        print(f"Total member baru ditambahkan: {created}")

if __name__ == '__main__':
    print("==========================================")
    print("🚀 MEMULAI IMPORT DATA CSV KE POSTGRESQL")
    print("==========================================")
    import_users()
    import_courses()
    import_members()
    print("==========================================")
    print("✅ IMPORT DATA CSV SELESAI!")
    print("==========================================")

