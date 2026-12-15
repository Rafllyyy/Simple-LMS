from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Profile


@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    """Pastikan setiap user punya profil dan role default."""
    if not created:
        return
    role = 'admin' if (instance.is_staff or instance.is_superuser) else 'mahasiswa'
    Profile.objects.get_or_create(user=instance, defaults={'role': role})
