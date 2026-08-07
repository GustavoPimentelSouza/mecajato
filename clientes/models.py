import re
from datetime import date

from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models

validar_placa = RegexValidator(
    regex=r'^[A-Z]{3}\d[A-Z0-9]\d{2}$',
    message='Placa inválida. Use o formato ABC1234 ou o padrão Mercosul ABC1D23.',
)


def ano_maximo_permitido():
    return date.today().year + 1


class Cliente(models.Model):
    nome = models.CharField(max_length=50)
    sobrenome = models.CharField(max_length=50)
    email = models.EmailField(max_length=254)
    telefone = models.CharField(max_length=20, blank=True)
    cpf = models.CharField(max_length=11, unique=True)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return self.nome

    def telefone_whatsapp(self):
        digitos = re.sub(r'\D', '', self.telefone or '')
        if not digitos:
            return ''
        if not digitos.startswith('55'):
            digitos = '55' + digitos
        return digitos

class Carro(models.Model):
    carro = models.CharField(max_length=50)
    placa = models.CharField(max_length=7, unique=True, validators=[validar_placa])
    ano = models.IntegerField(validators=[MinValueValidator(1900), MaxValueValidator(ano_maximo_permitido)])
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE)
    lavagens = models.IntegerField(default=0)
    consertos = models.IntegerField(default=0)
    ativo = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.carro

class LogAuditoria(models.Model):
    usuario = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    acao = models.CharField(max_length=50)
    descricao = models.CharField(max_length=255)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']

    def __str__(self) -> str:
        nome_usuario = self.usuario.get_username() if self.usuario else 'desconhecido'
        return f'{self.criado_em:%d/%m/%Y %H:%M} - {nome_usuario} - {self.acao}'


def registrar_log(usuario, acao, descricao):
    usuario_valido = usuario if usuario and usuario.is_authenticated else None
    LogAuditoria.objects.create(usuario=usuario_valido, acao=acao, descricao=descricao)