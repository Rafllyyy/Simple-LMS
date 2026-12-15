"""Model materi, komentar, dan pengumuman mata kuliah."""
from django.contrib.auth.models import User
from django.db import models

from .courses import Course, CourseMember


class CourseContent(models.Model):
    name = models.CharField("judul konten", max_length=200)
    description = models.TextField("deskripsi", default='-')
    video_url = models.CharField('URL Video', max_length=200, null=True, blank=True)
    file_attachment = models.FileField("File", upload_to='attachments/', null=True, blank=True)
    course_id = models.ForeignKey(
        Course,
        verbose_name="matkul",
        on_delete=models.RESTRICT,
        related_name='contents'
    )
    parent_id = models.ForeignKey(
        "self",
        verbose_name="induk",
        on_delete=models.RESTRICT,
        null=True,
        blank=True,
        related_name='subcontents'
    )
    order = models.PositiveIntegerField("urutan", default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Konten Matkul"
        verbose_name_plural = "Konten Matkul"
        ordering = ['order', 'created_at']

    def __str__(self) -> str:
        return f"[{self.course_id}] {self.name}"


class Comment(models.Model):
    content_id = models.ForeignKey(
        CourseContent,
        verbose_name="konten",
        on_delete=models.CASCADE,
        related_name='comments'
    )
    member_id = models.ForeignKey(
        CourseMember,
        verbose_name="pengguna",
        on_delete=models.CASCADE,
        related_name='comments',
        null=True,
        blank=True,
    )
    author = models.ForeignKey(
        User,
        verbose_name="penulis",
        on_delete=models.CASCADE,
        related_name='comments',
        null=True,
        blank=True,
    )
    comment = models.TextField('komentar')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Komentar"
        verbose_name_plural = "Komentar"

    def __str__(self) -> str:
        member_name = getattr(self.member_id.user_id, 'username', 'user')
        content_name = getattr(self.content_id, 'name', 'konten')
        return f"Komen: {content_name} - {member_name}"


class Announcement(models.Model):
    course = models.ForeignKey(
        Course,
        verbose_name="matkul",
        on_delete=models.CASCADE,
        related_name='announcements'
    )
    author = models.ForeignKey(
        User,
        verbose_name="penulis",
        on_delete=models.CASCADE,
        related_name='announcements'
    )
    title = models.CharField("judul", max_length=200)
    body = models.TextField("isi")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Pengumuman"
        verbose_name_plural = "Pengumuman"
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"[{self.course.name}] {self.title}"
