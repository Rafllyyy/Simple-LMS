"""Shared fixture dan helper untuk test REST API LMS."""
from django.contrib.auth.models import User
from django.core.cache import cache
from django.test import TestCase
from rest_framework.authtoken.models import Token
from rest_framework.test import APIClient

from ..models import (
    Course,
    CourseContent,
    CourseMember,
    Profile,
    Question,
    Quiz,
)


def make_user(username, role, password='secret123', **extra):
    user = User.objects.create_user(username=username, password=password, **extra)
    profile, _ = Profile.objects.get_or_create(user=user)
    profile.role = role
    profile.save()
    return user


class BaseAPITestCase(TestCase):
    def setUp(self):
        cache.clear()
        self.admin = make_user('admin1', 'admin')
        self.dosen = make_user('dosen1', 'dosen')
        self.dosen2 = make_user('dosen2', 'dosen')
        self.mhs = make_user('mhs1', 'mahasiswa')
        self.mhs2 = make_user('mhs2', 'mahasiswa')
        self.outsider = make_user('mhs3', 'mahasiswa')

        for user in (self.mhs, self.mhs2):
            Profile.objects.filter(user=user).update(nim_nip=f'NIM-{user.username}')
            user.email = f'{user.username}@lms.local'
            user.save(update_fields=['email'])

        self.course = Course.objects.create(
            code='TST01', name='Mata Kuliah Uji', teacher=self.dosen
        )
        self.other_course = Course.objects.create(
            code='TST02', name='Mata Kuliah Lain', teacher=self.dosen2
        )
        CourseMember.objects.create(course_id=self.course, user_id=self.mhs)
        CourseMember.objects.create(course_id=self.course, user_id=self.mhs2)
        self.content = CourseContent.objects.create(
            course_id=self.course, name='Materi Uji'
        )

    def client_for(self, user):
        token, _ = Token.objects.get_or_create(user=user)
        client = APIClient()
        client.credentials(HTTP_AUTHORIZATION=f'Token {token.key}')
        return client

    def make_quiz(self, **overrides):
        data = {
            'course': self.course,
            'created_by': self.dosen,
            'title': 'Kuis Uji',
            'duration_minutes': 15,
            'is_published': True,
        }
        data.update(overrides)
        quiz = Quiz.objects.create(**data)
        question = Question.objects.create(
            quiz=quiz,
            text='2 + 2 = ?',
            option_a='3',
            option_b='4',
            option_c='5',
            option_d='6',
            correct_option='B',
            points=10,
        )
        return quiz, question
