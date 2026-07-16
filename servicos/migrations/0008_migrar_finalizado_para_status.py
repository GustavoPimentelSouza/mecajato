from django.db import migrations


def migrar_finalizado_para_status(apps, schema_editor):
    Servico = apps.get_model('servicos', 'Servico')
    Servico.objects.filter(finalizado=True).update(status='F')
    Servico.objects.filter(finalizado=False).update(status='EA')


def reverter(apps, schema_editor):
    Servico = apps.get_model('servicos', 'Servico')
    Servico.objects.filter(status='F').update(finalizado=True)
    Servico.objects.exclude(status='F').update(finalizado=False)


class Migration(migrations.Migration):
    dependencies = [
        ("servicos", "0007_servico_status"),
    ]

    operations = [
        migrations.RunPython(migrar_finalizado_para_status, reverter),
    ]
