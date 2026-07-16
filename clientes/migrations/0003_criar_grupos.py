from django.db import migrations


def criar_permissoes_pendentes(config_labels):
    from django.apps import apps as apps_reais
    from django.contrib.auth.management import create_permissions

    for app_config in apps_reais.get_app_configs():
        if app_config.label not in config_labels:
            continue
        create_permissions(app_config, verbosity=0)


def criar_grupos(apps, schema_editor):
    criar_permissoes_pendentes({'clientes', 'servicos'})

    Group = apps.get_model('auth', 'Group')
    Permission = apps.get_model('auth', 'Permission')

    Group.objects.get_or_create(name='Atendentes')

    gerentes, _ = Group.objects.get_or_create(name='Gerentes')
    delete_carro = Permission.objects.get(content_type__app_label='clientes', codename='delete_carro')
    can_cancel_servico = Permission.objects.get(content_type__app_label='servicos', codename='can_cancel_servico')
    gerentes.permissions.set([delete_carro, can_cancel_servico])


def remover_grupos(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    Group.objects.filter(name__in=['Atendentes', 'Gerentes']).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('clientes', '0002_alter_carro_placa_alter_cliente_cpf'),
        ('servicos', '0010_alter_servico_options'),
        ('auth', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(criar_grupos, remover_grupos),
    ]
