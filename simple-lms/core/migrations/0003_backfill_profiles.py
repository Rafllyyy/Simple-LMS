from django.db import migrations


def backfill_profiles(apps, schema_editor):
    """Buat Profile untuk user lama dan tentukan role-nya."""
    User = apps.get_model('auth', 'User')
    Course = apps.get_model('core', 'Course')
    Profile = apps.get_model('core', 'Profile')

    teacher_ids = set(Course.objects.values_list('teacher_id', flat=True))
    for user in User.objects.all():
        if user.is_superuser or user.is_staff:
            role = 'admin'
        elif user.id in teacher_ids:
            role = 'dosen'
        else:
            role = 'mahasiswa'
        Profile.objects.get_or_create(user=user, defaults={'role': role})


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0002_alter_coursecontent_options_course_code_and_more'),
    ]

    operations = [
        migrations.RunPython(backfill_profiles, migrations.RunPython.noop),
    ]
