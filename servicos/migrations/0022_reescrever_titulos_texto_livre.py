from django.db import migrations

CATEGORIAS = {
    'TVM': 'Trocar válvula do motor',
    'TO': 'Trocar óleo',
    'B': 'Balanceamento',
}

TIPOS_LAVAGEM = {
    'S': 'Lavagem simples',
    'P': 'Lavagem premium',
    'D': 'Lavagem diamante',
}


def reescrever(apps, schema_editor):
    CategoriaManutencao = apps.get_model('servicos', 'CategoriaManutencao')
    TipoLavagem = apps.get_model('servicos', 'TipoLavagem')

    for codigo, texto in CATEGORIAS.items():
        CategoriaManutencao.objects.filter(titulo=codigo).update(titulo=texto)

    for codigo, texto in TIPOS_LAVAGEM.items():
        TipoLavagem.objects.filter(titulo=codigo).update(titulo=texto)


def reverter(apps, schema_editor):
    CategoriaManutencao = apps.get_model('servicos', 'CategoriaManutencao')
    TipoLavagem = apps.get_model('servicos', 'TipoLavagem')

    for codigo, texto in CATEGORIAS.items():
        CategoriaManutencao.objects.filter(titulo=texto).update(titulo=codigo)

    for codigo, texto in TIPOS_LAVAGEM.items():
        TipoLavagem.objects.filter(titulo=texto).update(titulo=codigo)


class Migration(migrations.Migration):
    dependencies = [
        ('servicos', '0021_alter_categoriamanutencao_titulo_and_more'),
    ]

    operations = [
        migrations.RunPython(reescrever, reverter),
    ]
