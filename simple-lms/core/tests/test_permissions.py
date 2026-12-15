"""Test izin akses per role, privasi data, dan validasi upload."""
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile

from ..models import Comment, CourseMember, ForumTopic
from .base import BaseAPITestCase


class PermissionTests(BaseAPITestCase):
    def test_only_admin_can_create_or_manage_courses(self):
        payload = {
            'code': 'NEW01',
            'name': 'Baru',
            'teacher_id': self.dosen.id,
        }
        self.assertEqual(
            self.client_for(self.mhs)
            .post('/api/courses/', payload, format='json')
            .status_code,
            403,
        )
        self.assertEqual(
            self.client_for(self.dosen)
            .post('/api/courses/', payload, format='json')
            .status_code,
            403,
        )
        self.assertEqual(
            self.client_for(self.admin)
            .post('/api/courses/', payload, format='json')
            .status_code,
            201,
        )
        duplicate = self.client_for(self.admin).post(
            '/api/courses/', payload, format='json'
        )
        self.assertEqual(duplicate.status_code, 400)

    def test_non_participant_cannot_read_course(self):
        response = self.client_for(self.outsider).get(
            f'/api/courses/{self.course.id}/'
        )
        self.assertEqual(response.status_code, 403)

    def test_only_course_manager_can_announce(self):
        payload = {'title': 'Info', 'body': 'Isi'}
        self.assertEqual(
            self.client_for(self.mhs)
            .post(
                f'/api/courses/{self.course.id}/announcements/',
                payload,
                format='json',
            )
            .status_code,
            403,
        )
        self.assertEqual(
            self.client_for(self.dosen2)
            .post(
                f'/api/courses/{self.course.id}/announcements/',
                payload,
                format='json',
            )
            .status_code,
            403,
        )
        self.assertEqual(
            self.client_for(self.dosen)
            .post(
                f'/api/courses/{self.course.id}/announcements/',
                payload,
                format='json',
            )
            .status_code,
            201,
        )

    def test_forum_edit_owner_or_manager_only(self):
        topic = ForumTopic.objects.create(
            course=self.course, author=self.mhs, title='Topik', body='Isi'
        )
        self.assertEqual(
            self.client_for(self.mhs2)
            .patch(f'/api/forum/{topic.id}/', {'title': 'X'}, format='json')
            .status_code,
            403,
        )
        self.assertEqual(
            self.client_for(self.mhs)
            .patch(f'/api/forum/{topic.id}/', {'title': 'Milik sendiri'}, format='json')
            .status_code,
            200,
        )
        self.assertEqual(
            self.client_for(self.dosen)
            .patch(f'/api/forum/{topic.id}/', {'title': 'Oleh dosen'}, format='json')
            .status_code,
            200,
        )

    def test_only_admin_can_manage_users(self):
        self.assertEqual(
            self.client_for(self.mhs).get('/api/users/').status_code, 403
        )
        created = self.client_for(self.admin).post(
            '/api/users/',
            {
                'username': 'dosenbaru',
                'password': 'rahasia123',
                'role': 'dosen',
                'first_name': 'Dosen',
                'last_name': 'Baru',
            },
            format='json',
        )
        self.assertEqual(created.status_code, 201)
        user = User.objects.get(username='dosenbaru')
        self.assertEqual(user.profile.role, 'dosen')
        self.assertEqual(
            self.client_for(self.admin)
            .delete(f'/api/users/{self.admin.id}/')
            .status_code,
            400,
        )

    def test_lecturer_can_comment_on_content(self):
        response = self.client_for(self.dosen).post(
            f'/api/contents/{self.content.id}/comments/',
            {'comment': 'Catatan dosen'},
            format='json',
        )
        self.assertEqual(response.status_code, 201)
        comment = Comment.objects.get(content_id=self.content)
        self.assertEqual(comment.author_id, self.dosen.id)


class PrivacyAndUploadTests(BaseAPITestCase):
    def test_comment_author_hides_private_fields(self):
        Comment.objects.create(
            content_id=self.content,
            member_id=CourseMember.objects.get(
                course_id=self.course, user_id=self.mhs
            ),
            comment='Halo',
        )
        response = self.client_for(self.mhs2).get(
            f'/api/contents/{self.content.id}/comments/'
        )
        self.assertEqual(response.status_code, 200)
        author = response.data['comments'][0]['author']
        self.assertNotIn('email', author)
        self.assertNotIn('nim_nip', author)
        self.assertEqual(author['username'], 'mhs1')

    def test_disallowed_upload_extension_rejected(self):
        response = self.client_for(self.dosen).post(
            f'/api/courses/{self.course.id}/contents/',
            {
                'name': 'File berbahaya',
                'file_attachment': SimpleUploadedFile(
                    'payload.exe', b'MZ', content_type='application/octet-stream'
                ),
            },
            format='multipart',
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('tidak diizinkan', response.data['detail'])
