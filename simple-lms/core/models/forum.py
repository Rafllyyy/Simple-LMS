"""Model forum diskusi mata kuliah."""
from django.contrib.auth.models import User
from django.db import models

from .courses import Course


class ForumTopic(models.Model):
    course = models.ForeignKey(
        Course,
        verbose_name="matkul",
        on_delete=models.CASCADE,
        related_name='forum_topics'
    )
    author = models.ForeignKey(
        User,
        verbose_name="pembuat",
        on_delete=models.CASCADE,
        related_name='forum_topics'
    )
    title = models.CharField("judul topik", max_length=200)
    body = models.TextField("isi")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Topik Forum"
        verbose_name_plural = "Topik Forum"
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"[{self.course.name}] {self.title}"


class ForumPost(models.Model):
    topic = models.ForeignKey(
        ForumTopic,
        verbose_name="topik",
        on_delete=models.CASCADE,
        related_name='posts'
    )
    author = models.ForeignKey(
        User,
        verbose_name="penulis",
        on_delete=models.CASCADE,
        related_name='forum_posts'
    )
    body = models.TextField("isi balasan")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Balasan Forum"
        verbose_name_plural = "Balasan Forum"
        ordering = ['created_at']

    def __str__(self) -> str:
        return f"Balasan {self.topic.title} oleh {self.author.username}"
