from django.db import migrations

CARGOS = ['Mecânica', 'Lavagem']


def criar_cargos(apps, schema_editor):
    Cargo = apps.get_model('servicos', 'Cargo')
    for nome in CARGOS:
        Cargo.objects.get_or_create(nome=nome)


def remover_cargos(apps, schema_editor):
    Cargo = apps.get_model('servicos', 'Cargo')
    Cargo.objects.filter(nome__in=CARGOS).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('servicos', '0024_cargo_alter_funcionario_cargo'),
    ]

    operations = [
        migrations.RunPython(criar_cargos, remover_cargos),
    ]
