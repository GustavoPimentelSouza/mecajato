from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [
        ("servicos", "0008_migrar_finalizado_para_status"),
    ]

    operations = [
        migrations.RemoveField(
            model_name="servico",
            name="finalizado",
        ),
    ]
