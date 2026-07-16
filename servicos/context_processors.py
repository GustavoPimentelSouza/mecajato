from django.utils import timezone

from .models import Agendamento


def agendamentos_hoje(request):
    if not request.user.is_authenticated:
        return {}

    return {
        'agendamentos_hoje_count': Agendamento.objects.filter(data_hora__date=timezone.localdate()).count(),
    }
