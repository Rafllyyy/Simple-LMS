"""Seed data demo LMS ala Kulino.

Jalankan:
    python manage.py seed_lms
"""
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import (
    Announcement,
    Assignment,
    Comment,
    Course,
    CourseContent,
    CourseMember,
    ForumPost,
    ForumTopic,
    Profile,
    Question,
    Quiz,
    QuizAttempt,
    Submission,
)


USERS = [
    # username, password, role, fullname, email, nim_nip, is_staff
    ('admin', 'admin123', 'admin', 'Administrator LMS', 'admin@lms.local', '-', True),
    ('dosen1', 'dosen123', 'dosen', 'Rafly Ramadhani, M.Kom', 'rafly@lms.local', '1202416066', False),
    ('dosen2', 'dosen123', 'dosen', 'Dr. Andi Wijaya', 'andi@lms.local', '0612078501', False),
    ('mhs1', 'mhs123', 'mahasiswa', 'Budi Santoso', 'budi@lms.local', 'A11.2024.16066', False),
    ('mhs2', 'mhs123', 'mahasiswa', 'Siti Nurhaliza', 'siti@lms.local', 'A11.2024.16067', False),
    ('mhs3', 'mhs123', 'mahasiswa', 'Agus Pratama', 'agus@lms.local', 'A11.2024.16068', False),
]


class Command(BaseCommand):
    help = 'Membuat data demo LMS (user, course, materi, tugas, kuis, forum).'

    def handle(self, *args, **options):
        users = self.create_users()
        courses = self.create_courses(users)
        self.enroll(users, courses)
        self.create_contents(courses)
        self.create_announcements(courses, users)
        self.create_assignments(courses, users)
        self.create_quizzes(courses, users)
        self.create_forum(courses, users)
        self.create_comments(courses, users)
        self.stdout.write(self.style.SUCCESS(
            'Seed LMS selesai. Login demo: admin/admin123, dosen1/dosen123, mhs1/mhs123'
        ))

    # ------------------------------------------------------------------
    def create_users(self):
        users = {}
        for username, password, role, fullname, email, nim_nip, is_staff in USERS:
            first_name, _, last_name = fullname.partition(' ')
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name,
                    'is_staff': is_staff,
                    'is_superuser': is_staff and username == 'admin',
                },
            )
            if created:
                user.set_password(password)
                user.save()
            Profile.objects.update_or_create(
                user=user,
                defaults={'role': role, 'nim_nip': nim_nip},
            )
            users[username] = user
        return users

    def create_courses(self, users):
        data = [
            ('PSS01', 'Pemrograman Sisi Server', users['dosen1'],
             'Membangun aplikasi web server-side dengan Django, REST API, dan PostgreSQL.'),
            ('WEB01', 'Pemrograman Web', users['dosen1'],
             'Dasar HTML, CSS, JavaScript, dan framework frontend modern.'),
            ('BD01', 'Basis Data', users['dosen2'],
             'Perancangan basis data relasional, SQL, normalisasi, dan optimasi query.'),
        ]
        courses = {}
        for code, name, teacher, description in data:
            course, _ = Course.objects.get_or_create(
                code=code,
                defaults={
                    'name': name,
                    'teacher': teacher,
                    'description': description,
                    'price': 25000,
                    'is_active': True,
                },
            )
            courses[code] = course
        return courses

    def enroll(self, users, courses):
        mapping = {
            'PSS01': ['mhs1', 'mhs2'],
            'WEB01': ['mhs2', 'mhs3'],
            'BD01': ['mhs1'],
        }
        for code, usernames in mapping.items():
            for username in usernames:
                CourseMember.objects.get_or_create(
                    course_id=courses[code],
                    user_id=users[username],
                )

    def create_contents(self, courses):
        contents = {
            'PSS01': [
                ('Pertemuan 1 — Pengenalan Django', 'Instalasi Python, virtualenv, struktur project Django, dan konsep MVT.'),
                ('Pertemuan 2 — Model & ORM', 'Membuat model, migrasi database, dan query ORM dasar.'),
                ('Pertemuan 3 — REST API', 'Membangun API dengan Django REST Framework dan token authentication.'),
            ],
            'WEB01': [
                ('Pertemuan 1 — HTML Dasar', 'Struktur dokumen HTML, semantic tag, dan form.'),
                ('Pertemuan 2 — CSS Layout', 'Flexbox, grid, responsive design, dan Tailwind CSS.'),
            ],
            'BD01': [
                ('Pertemuan 1 — Relasi Tabel', 'Primary key, foreign key, one-to-many, dan many-to-many.'),
                ('Pertemuan 2 — SQL Join', 'INNER JOIN, LEFT JOIN, agregasi, dan subquery.'),
            ],
        }
        for code, items in contents.items():
            for index, (name, description) in enumerate(items, start=1):
                CourseContent.objects.get_or_create(
                    course_id=courses[code],
                    name=name,
                    defaults={'description': description, 'order': index},
                )

    def create_announcements(self, courses, users):
        data = [
            ('PSS01', 'UTS Minggu Depan', 'UTS dilaksanakan minggu depan secara take-home. Kumpulkan melalui menu Tugas.'),
            ('WEB01', 'Perubahan Jadwal', 'Kelas minggu ini digeser ke hari Jumat pukul 10.00 WIB.'),
        ]
        for code, title, body in data:
            Announcement.objects.get_or_create(
                course=courses[code],
                title=title,
                defaults={'body': body, 'author': users['dosen1']},
            )

    def create_assignments(self, courses, users):
        now = timezone.now()
        data = [
            ('PSS01', 'Tugas 1 — CRUD Django', 'Buat aplikasi CRUD sederhana dengan Django dan tampilkan daftar data.', now + timedelta(days=7), 100),
            ('PSS01', 'Tugas 2 — REST API', 'Bangun endpoint API untuk model Course dan CourseMember.', now + timedelta(days=14), 100),
            ('WEB01', 'Tugas 1 — Landing Page', 'Buat landing page responsif menggunakan HTML dan CSS.', now + timedelta(days=5), 100),
        ]
        assignments = {}
        for code, title, description, due_date, max_score in data:
            assignment, _ = Assignment.objects.get_or_create(
                course=courses[code],
                title=title,
                defaults={
                    'description': description,
                    'due_date': due_date,
                    'max_score': max_score,
                    'created_by': users['dosen1'],
                },
            )
            assignments[title] = assignment

        pss = courses['PSS01']
        members = {m.user_id.username: m for m in pss.coursemember.select_related('user_id')}
        tugas1 = assignments['Tugas 1 — CRUD Django']
        if 'mhs1' in members:
            Submission.objects.get_or_create(
                assignment=tugas1,
                member=members['mhs1'],
                defaults={
                    'text': 'Berikut link repository dan screenshot aplikasi CRUD saya.',
                    'score': 85,
                    'feedback': 'Bagus, tambahkan validasi form.',
                    'graded_by': users['dosen1'],
                    'graded_at': now,
                },
            )
        if 'mhs2' in members:
            Submission.objects.get_or_create(
                assignment=tugas1,
                member=members['mhs2'],
                defaults={'text': 'Saya mengumpulkan file melalui lampiran.'},
            )

    def create_quizzes(self, courses, users):
        quiz, created = Quiz.objects.get_or_create(
            course=courses['PSS01'],
            title='Kuis 1 — Dasar Django',
            defaults={
                'description': 'Kuis pilihan ganda tentang Django dan ORM.',
                'duration_minutes': 10,
                'is_published': True,
                'created_by': users['dosen1'],
            },
        )
        questions = [
            ('Apa kepanjangan dari ORM?', 'Object Relational Mapping', 'Object Runtime Module', 'Online Resource Manager', 'Output Render Method', 'A', 2),
            ('Perintah untuk membuat migrasi model adalah...', 'makemigrations', 'migrate', 'runserver', 'collectstatic', 'A', 2),
            ('File konfigurasi utama Django bernama...', 'settings.py', 'config.json', 'manage.py', 'urls.txt', 'A', 1),
        ]
        if created:
            for text, a, b, c, d, correct, points in questions:
                Question.objects.create(
                    quiz=quiz, text=text, option_a=a, option_b=b,
                    option_c=c, option_d=d, correct_option=correct, points=points,
                )

        quiz2, created2 = Quiz.objects.get_or_create(
            course=courses['WEB01'],
            title='Kuis 1 — HTML & CSS',
            defaults={
                'description': 'Kuis dasar HTML dan CSS (belum dipublikasikan).',
                'duration_minutes': 15,
                'is_published': False,
                'created_by': users['dosen1'],
            },
        )
        if created2:
            Question.objects.create(
                quiz=quiz2,
                text='Tag untuk membuat paragraf adalah...',
                option_a='<p>', option_b='<div>', option_c='<span>', option_d='<br>',
                correct_option='A', points=1,
            )

    def create_forum(self, courses, users):
        topic, created = ForumTopic.objects.get_or_create(
            course=courses['PSS01'],
            title='Diskusi seputar error saat migrate',
            defaults={
                'body': 'Ada yang pernah mengalami error saat menjalankan migrate? Bagaimana solusinya?',
                'author': users['mhs1'],
            },
        )
        if created:
            ForumPost.objects.create(
                topic=topic,
                author=users['dosen1'],
                body='Cek dulu koneksi database dan pastikan container PostgreSQL sudah berjalan.',
            )
            ForumPost.objects.create(
                topic=topic,
                author=users['mhs2'],
                body='Terima kasih, ternyata env POSTGRES_HOST saya salah.',
            )

    def create_comments(self, courses, users):
        content = CourseContent.objects.filter(
            course_id=courses['PSS01'], name__icontains='Pertemuan 1'
        ).first()
        if not content:
            return
        member = CourseMember.objects.filter(
            course_id=courses['PSS01'], user_id=users['mhs1']
        ).first()
        if member:
            Comment.objects.get_or_create(
                content_id=content,
                member_id=member,
                comment='Materi pertemuan 1 sangat membantu, terima kasih.',
            )
