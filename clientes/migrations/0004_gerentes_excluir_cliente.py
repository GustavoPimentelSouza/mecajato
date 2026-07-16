from django.db import migrations


def criar_permissoes_pendentes(config_labels):
    from django.apps import apps as apps_reais
    from django.contrib.auth.management import create_permissions

    for app_config in apps_reais.get_app_configs():
        if app_config.label not in config_labels:
            continue
        create_permissions(app_config, verbosity=0)


def adicionar_permissao(apps, schema_editor):
    criar_permissoes_pendentes({'clientes'})

    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')

    try:
        gerentes = Group.objects.get(name='Gerentes')
    except Group.DoesNotExist:
        return

    delete_cliente = Permission.objects.get(content_type__app_label='clientes', codename='delete_cliente')
    gerentes.permissions.add(delete_cliente)


def remover_permissao(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')

    try:
        gerentes = Group.objects.get(name='Gerentes')
        delete_cliente = Permission.objects.get(content_type__app_label='clientes', codename='delete_cliente')
        gerentes.permissions.remove(delete_cliente)
    except (Group.DoesNotExist, Permission.DoesNotExist):
        pass


class Migration(migrations.Migration):
    dependencies = [
        ('clientes', '0003_criar_grupos'),
    ]

    operations = [
        migrations.RunPython(adicionar_permissao, remover_permissao),
    ]
