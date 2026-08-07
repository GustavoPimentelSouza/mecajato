from django.db.models import TextChoices

class ChoicesStatusServico(TextChoices):
    EM_ANDAMENTO = 'EA', 'Em andamento'
    FINALIZADO = 'F', 'Finalizado'
    CANCELADO = 'C', 'Cancelado'