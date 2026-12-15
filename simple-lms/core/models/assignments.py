"""Model tugas dan pengumpulan tugas."""
from django.contrib.auth.models import User
from django.db import models

from .courses import Course, CourseMember


class Assignment(models.Model):
    course = models.ForeignKey(
        Course,
        verbose_name="matkul",
        on_delete=models.CASCADE,
        related_name='assignments'
    )
    created_by = models.ForeignKey(
        User,
        verbose_name="dibuat oleh",
        on_delete=models.CASCADE,
        related_name='assignments_created'
    )
    title = models.CharField("judul tugas", max_length=200)
    description = models.TextField("instruksi", default='-')
    due_date = models.DateTimeField("batas pengumpulan", null=True, blank=True)
    max_score = models.PositiveIntegerField("nilai maksimal", default=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Tugas"
        verbose_name_plural = "Tugas"
        ordering = ['-created_at']

    def __str__(self) -> str:
        return f"[{self.course.name}] {self.title}"


class Submission(models.Model):
    assignment = models.ForeignKey(
        Assignment,
        verbose_name="tugas",
        on_delete=models.CASCADE,
        related_name='submissions'
    )
    member = models.ForeignKey(
        CourseMember,
        verbose_name="mahasiswa",
        on_delete=models.CASCADE,
        related_name='submissions'
    )
    text = models.TextField("jawaban", blank=True, default='')
    file = models.FileField("file jawaban", upload_to='submissions/', null=True, blank=True)
    submitted_at = models.DateTimeField("dikumpulkan pada", auto_now_add=True)
    is_late = models.BooleanField("terlambat", default=False)
    score = models.FloatField("nilai", null=True, blank=True)
    feedback = models.TextField("umpan balik", blank=True, default='')
    graded_by = models.ForeignKey(
        User,
        verbose_name="dinilai oleh",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='graded_submissions'
    )
    graded_at = models.DateTimeField("dinilai pada", null=True, blank=True)

    class Meta:
        verbose_name = "Pengumpulan Tugas"
        verbose_name_plural = "Pengumpulan Tugas"
        unique_together = [['assignment', 'member']]
        ordering = ['-submitted_at']

    def __str__(self) -> str:
        return f"{self.assignment.title} - {self.member.user_id.username}"
