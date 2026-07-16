from decimal import Decimal

from django.db import migrations

TIPOS = [
    (
        'S',
        'Lavagem externa: carroceria, rodas, vidros e retrovisores. Sem limpeza do interior.',
        Decimal('40.00'),
    ),
    (
        'P',
        'Lavagem externa completa + aspiração e limpeza do interior (bancos, painel, tapetes e vidros internos).',
        Decimal('80.00'),
    ),
    (
        'D',
        'Detalhamento completo: tudo da Premium + higienização de estofados, cera protetora na pintura e pretinho nos pneus.',
        Decimal('150.00'),
    ),
]


def criar_tipos(apps, schema_editor):
    TipoLavagem = apps.get_model('servicos', 'TipoLavagem')
    for titulo, descricao, preco in TIPOS:
        TipoLavagem.objects.get_or_create(titulo=titulo, defaults={'descricao': descricao, 'preco': preco})


def remover_tipos(apps, schema_editor):
    TipoLavagem = apps.get_model('servicos', 'TipoLavagem')
    TipoLavagem.objects.filter(titulo__in=[t[0] for t in TIPOS]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('servicos', '0017_tipolavagem_descricao'),
    ]

    operations = [
        migrations.RunPython(criar_tipos, remover_tipos),
    ]
