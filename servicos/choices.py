from django.db.models import TextChoices

class ChoicesCategoriaManutencao(TextChoices):
    TROCAR_VALVULA_MOTOR = 'TVM', 'Trocar válvula do motor'
    TROCAR_OLEO = "TO", "Trocar óleo"
    BALANCEAMENTO = "B", "Balanceamento"

class ChoicesStatusServico(TextChoices):
    EM_ANDAMENTO = 'EA', 'Em andamento'
    FINALIZADO = 'F', 'Finalizado'
    CANCELADO = 'C', 'Cancelado'

class ChoicesTipoLavagem(TextChoices):
    SIMPLES = 'S', 'Lavagem simples'
    PREMIUM = 'P', 'Lavagem premium'
    DIAMANTE = 'D', 'Lavagem diamante'

class ChoicesCargoFuncionario(TextChoices):
    MECANICO = 'M', 'Mecânica'
    LAVAGEM = 'L', 'Lavagem'