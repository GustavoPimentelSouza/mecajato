from datetime import datetime, time

from django.db import migrations
from django.utils import timezone


def preencher_finalizado_em(apps, schema_editor):
    Servico = apps.get_model('servicos', 'Servico')

    for servico in Servico.objects.filter(status='F', finalizado_em__isnull=True):
        data_referencia = servico.data_entrega or servico.data_inicio
        if not data_referencia:
            continue

        momento = datetime.combine(data_referencia, time(12, 0))
        if timezone.is_naive(momento):
            momento = timezone.make_aware(momento)

        servico.finalizado_em = momento
        servico.save(update_fields=['finalizado_em'])


def reverter(apps, schema_editor):
    Servico = apps.get_model('servicos', 'Servico')
    Servico.objects.filter(status='F').update(finalizado_em=None)


class Migration(migrations.Migration):
    dependencies = [
        ('servicos', '0013_servico_finalizado_em'),
    ]

    operations = [
        migrations.RunPython(preencher_finalizado_em, reverter),
    ]
