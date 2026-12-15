"""Model kuis, soal, dan percobaan kuis."""
from django.contrib.auth.models import User
from django.db import models

from .courses import Course, CourseMember


class Quiz(models.Model):
    course = models.ForeignKey(
        Course,
        verbose_name="matkul",
        on_delete=models.CASCADE,
        related_name='quizzes'
    )
    created_by = models.ForeignKey(
        User,
        verbose_name="dibuat oleh",
        on_delete=models.CASCADE,
        related_name='quizzes_created'
    )
    title = models.CharField("judul kuis", max_length=200)
    description = models.TextField("deskripsi", default='-')
    duration_minutes = models.PositiveIntegerField("durasi (menit)", default=15)
    is_published = models.BooleanField("dipublikasikan", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Kuis"
        verbose_name_plural = "Kuis"
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"[{self.course.name}] {self.title}"


OPTION_CHOICES = [
    ('A', 'A'),
    ('B', 'B'),
    ('C', 'C'),
    ('D', 'D'),
]


class Question(models.Model):
    quiz = models.ForeignKey(
        Quiz,
        verbose_name="kuis",
        on_delete=models.CASCADE,
        related_name='questions'
    )
    text = models.TextField("pertanyaan")
    option_a = models.CharField("pilihan A", max_length=300)
    option_b = models.CharField("pilihan B", max_length=300)
    option_c = models.CharField("pilihan C", max_length=300, blank=True, default='')
    option_d = models.CharField("pilihan D", max_length=300, blank=True, default='')
    correct_option = models.CharField("jawaban benar", max_length=1, choices=OPTION_CHOICES, default='A')
    points = models.PositiveIntegerField("poin", default=1)

    class Meta:
        verbose_name = "Soal Kuis"
        verbose_name_plural = "Soal Kuis"
        ordering = ['id']

    def __str__(self) -> str:
        return f"{self.quiz.title}: {self.text[:40]}"


class QuizAttempt(models.Model):
    quiz = models.ForeignKey(
        Quiz,
        verbose_name="kuis",
        on_delete=models.CASCADE,
        related_name='attempts'
    )
    member = models.ForeignKey(
        CourseMember,
        verbose_name="mahasiswa",
        on_delete=models.CASCADE,
        related_name='quiz_attempts'
    )
    answers = models.JSONField("jawaban", default=dict, blank=True)
    score = models.FloatField("poin didapat", default=0)
    started_at = models.DateTimeField("mulai dikerjakan", null=True, blank=True)
    submitted_at = models.DateTimeField("dikumpulkan pada", null=True, blank=True)

    class Meta:
        verbose_name = "Percobaan Kuis"
        verbose_name_plural = "Percobaan Kuis"
        unique_together = [['quiz', 'member']]
        ordering = ['-submitted_at']

    def __str__(self) -> str:
        return f"{self.quiz.title} - {self.member.user_id.username} ({self.score})"
