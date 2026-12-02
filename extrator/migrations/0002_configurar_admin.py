import os

from django.contrib.auth.hashers import make_password
from django.db import migrations


def configurar_admin(apps, schema_editor):
    senha = os.getenv('NOTAVISION_ADMIN_PASSWORD')
    if not senha and os.getenv('RENDER') == 'true':
        raise RuntimeError('Configure NOTAVISION_ADMIN_PASSWORD no Render antes de publicar.')

    usuarios = apps.get_model('auth', 'User').objects.using(schema_editor.connection.alias)
    usuarios.filter(username__in=['admin', 'admin@unirv.edu.br']).update(
        is_active=False, password=make_password(None),
    )
    if senha:
        usuarios.update_or_create(
            username='admin123',
            defaults={
                'password': make_password(senha),
                'is_active': True,
                'is_staff': True,
                'is_superuser': True,
            },
        )


class Migration(migrations.Migration):
    dependencies = [
        ('extrator', '0001_initial'),
        ('auth', '0012_alter_user_first_name_max_length'),
    ]
    operations = [migrations.RunPython(configurar_admin)]
