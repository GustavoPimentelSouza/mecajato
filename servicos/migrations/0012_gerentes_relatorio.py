from django.db import migrations


def criar_permissoes_pendentes(config_labels):
    from django.apps import apps as apps_reais
    from django.contrib.auth.management import create_permissions

    for app_config in apps_reais.get_app_configs():
        if app_config.label not in config_labels:
            continue
        create_permissions(app_config, verbosity=0)


def adicionar_permissao(apps, schema_editor):
    criar_permissoes_pendentes({'servicos'})

    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')

    try:
        gerentes = Group.objects.get(name='Gerentes')
    except Group.DoesNotExist:
        return

    pode_ver_relatorio = Permission.objects.get(content_type__app_label='servicos', codename='pode_ver_relatorio')
    gerentes.permissions.add(pode_ver_relatorio)


def remover_permissao(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')

    try:
        gerentes = Group.objects.get(name='Gerentes')
        pode_ver_relatorio = Permission.objects.get(content_type__app_label='servicos', codename='pode_ver_relatorio')
        gerentes.permissions.remove(pode_ver_relatorio)
    except (Group.DoesNotExist, Permission.DoesNotExist):
        pass


class Migration(migrations.Migration):
    dependencies = [
        ('servicos', '0011_alter_servico_options_servico_carro_agendamento'),
        ('clientes', '0003_criar_grupos'),
    ]

    operations = [
        migrations.RunPython(adicionar_permissao, remover_permissao),
    ]
