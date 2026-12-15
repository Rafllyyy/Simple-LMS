"""Model mata kuliah dan keanggotaan peserta."""
from django.contrib.auth.models import User
from django.db import models


class Course(models.Model):
    code = models.CharField("kode matkul", max_length=20, blank=True, default='')
    name = models.CharField("nama matkul", max_length=100, db_index=True)
    description = models.TextField("deskripsi", default='-')
    price = models.IntegerField("harga", default=10000, db_index=True)
    image = models.ImageField("gambar", upload_to='courses/', null=True, blank=True)
    teacher = models.ForeignKey(
        User,
        verbose_name="pengajar",
        on_delete=models.RESTRICT,
        related_name='courses',
        db_index=True
    )
    is_active = models.BooleanField("aktif", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Mata Kuliah"
        verbose_name_plural = "Mata Kuliah"
        ordering = ['-created_at']
        constraints = [
            models.UniqueConstraint(
                fields=['code'],
                condition=~models.Q(code=''),
                name='unique_course_code_nonempty',
            ),
        ]

    def __str__(self) -> str:
        return f"{self.name} : {self.price}"


ROLE_OPTIONS = [
    ('std', "Siswa"),
    ('ast', "Asisten"),
]


class CourseMember(models.Model):
    course_id = models.ForeignKey(
        Course,
        verbose_name="matkul",
        on_delete=models.RESTRICT,
        related_name='coursemember'
    )
    user_id = models.ForeignKey(
        User,
        verbose_name="siswa",
        on_delete=models.RESTRICT,
        related_name='coursemember'
    )
    roles = models.CharField("peran", max_length=3, choices=ROLE_OPTIONS, default='std')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Subscriber Matkul"
        verbose_name_plural = "Subscriber Matkul"
        unique_together = [['course_id', 'user_id']]

    def __str__(self) -> str:
        return f"{self.course_id} : {self.user_id}"
