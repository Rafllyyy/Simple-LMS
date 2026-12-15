"""Test notifikasi in-app dan pemicunya."""
from ..models import (
    Assignment,
    CourseMember,
    ForumTopic,
    Notification,
    Submission,
)
from .base import BaseAPITestCase


class NotificationTests(BaseAPITestCase):
    def test_announcement_notifies_course_members_only(self):
        response = self.client_for(self.dosen).post(
            f'/api/courses/{self.course.id}/announcements/',
            {'title': 'Info', 'body': 'Kuliah besok pagi'},
            format='json',
        )
        self.assertEqual(response.status_code, 201)
        recipients = set(
            Notification.objects.filter(kind='announcement').values_list(
                'recipient__username', flat=True
            )
        )
        self.assertEqual(recipients, {'mhs1', 'mhs2'})

    def test_grade_notifies_student(self):
        assignment = Assignment.objects.create(
            course=self.course,
            created_by=self.dosen,
            title='Tugas Nilai',
            max_score=50,
        )
        member = CourseMember.objects.get(
            course_id=self.course, user_id=self.mhs
        )
        submission = Submission.objects.create(
            assignment=assignment, member=member, text='jawaban'
        )
        response = self.client_for(self.dosen).post(
            f'/api/submissions/{submission.id}/grade/',
            {'score': 45, 'feedback': 'Bagus'},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        notification = Notification.objects.get(
            recipient=self.mhs, kind='grade'
        )
        self.assertIn('45', notification.message)
        self.assertIn('Tugas Nilai', notification.title)

    def test_list_read_and_delete_own_notifications(self):
        first = Notification.objects.create(
            recipient=self.mhs, kind='system', title='Satu'
        )
        second = Notification.objects.create(
            recipient=self.mhs, kind='system', title='Dua'
        )
        Notification.objects.create(
            recipient=self.mhs2, kind='system', title='Milik orang lain'
        )
        client = self.client_for(self.mhs)

        listing = client.get('/api/notifications/')
        self.assertEqual(listing.status_code, 200)
        self.assertEqual(listing.data['unread_count'], 2)
        titles = [n['title'] for n in listing.data['notifications']]
        self.assertEqual(titles, ['Dua', 'Satu'])
        self.assertNotIn('Milik orang lain', titles)

        read = client.post(f'/api/notifications/{first.id}/read/')
        self.assertEqual(read.status_code, 200)
        self.assertEqual(read.data['unread_count'], 1)
        first.refresh_from_db()
        self.assertTrue(first.is_read)

        all_read = client.post('/api/notifications/read-all/')
        self.assertEqual(all_read.data['unread_count'], 0)
        self.assertEqual(
            Notification.objects.filter(
                recipient=self.mhs, is_read=False
            ).count(),
            0,
        )

        deleted = client.delete(f'/api/notifications/{second.id}/')
        self.assertEqual(deleted.status_code, 204)
        self.assertFalse(Notification.objects.filter(pk=second.pk).exists())

    def test_cannot_read_other_users_notification(self):
        notification = Notification.objects.create(
            recipient=self.mhs2, kind='system', title='Rahasia'
        )
        response = self.client_for(self.mhs).post(
            f'/api/notifications/{notification.id}/read/'
        )
        self.assertEqual(response.status_code, 404)
        notification.refresh_from_db()
        self.assertFalse(notification.is_read)

    def test_publishing_quiz_notifies_members(self):
        quiz, _ = self.make_quiz(is_published=False)
        response = self.client_for(self.dosen).patch(
            f'/api/quizzes/{quiz.id}/',
            {'is_published': True},
            format='json',
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Notification.objects.filter(kind='quiz').count(), 2)
        self.assertFalse(
            Notification.objects.filter(recipient=self.dosen).exists()
        )

    def test_forum_reply_notifies_topic_author_once(self):
        topic = ForumTopic.objects.create(
            course=self.course, author=self.mhs, title='Topik', body='Isi'
        )
        response = self.client_for(self.mhs2).post(
            f'/api/forum/{topic.id}/reply/',
            {'body': 'Balasan pertama'},
            format='json',
        )
        self.assertEqual(response.status_code, 201)
        notification = Notification.objects.get(
            recipient=self.mhs, kind='forum'
        )
        self.assertIn('Balasan', notification.title)

        # Balasan dari penulis topik sendiri tidak membuat notifikasi baru.
        self.client_for(self.mhs).post(
            f'/api/forum/{topic.id}/reply/',
            {'body': 'Balasan sendiri'},
            format='json',
        )
        self.assertEqual(
            Notification.objects.filter(
                recipient=self.mhs, kind='forum'
            ).count(),
            1,
        )
