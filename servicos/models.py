from django.db import models
from django.core.validators import MinValueValidator
from django.utils import timezone
from .choices import ChoicesCategoriaManutencao, ChoicesStatusServico, ChoicesTipoLavagem, ChoicesCargoFuncionario
from clientes.models import Cliente, Carro
from datetime import datetime
from decimal import Decimal
from secrets import token_hex, token_urlsafe

class CategoriaManutencao(models.Model):
      titulo = models.CharField(max_length=30, choices=ChoicesCategoriaManutencao.choices)
      preco = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal('0'))])

      def __str__(self) -> str:
          return self.titulo

class TipoLavagem(models.Model):
      titulo = models.CharField(max_length=30, choices=ChoicesTipoLavagem.choices)
      descricao = models.CharField(max_length=255, blank=True)
      preco = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal('0'))])

      def __str__(self) -> str:
          return self.get_titulo_display()

class ServicoAdicional(models.Model):
     titulo = models.CharField(max_length=30)
     descricao = models.TextField()
     preco = models.DecimalField(max_digits=8, decimal_places=2, validators=[MinValueValidator(Decimal('0'))])

     def __str__(self) -> str:
          return self.titulo

class Funcionario(models.Model):
      nome = models.CharField(max_length=50)
      cargo = models.CharField(max_length=1, choices=ChoicesCargoFuncionario.choices)
      ativo = models.BooleanField(default=True)

      def __str__(self) -> str:
          return f'{self.nome} ({self.get_cargo_display()})'

class Servico(models.Model):
      titulo = models.CharField (max_length=30)
      cliente = models.ForeignKey(Cliente, on_delete=models.SET_NULL, null=True)
      carro = models.ForeignKey(Carro, on_delete=models.SET_NULL, null=True, blank=True, related_name='servicos')
      categoria_manutencao = models.ManyToManyField(CategoriaManutencao, blank=True)
      tipo_lavagem = models.ForeignKey(TipoLavagem, on_delete=models.SET_NULL, null=True, blank=True)
      data_inicio = models.DateField(null=True)
      data_entrega = models.DateField(null=True)
      status = models.CharField(
          max_length=2,
          choices=ChoicesStatusServico.choices,
          default=ChoicesStatusServico.EM_ANDAMENTO,
      )
      protocolo = models.CharField(max_length=52, null=True, blank=True)
      identificador = models.CharField(max_length=24, null=True, blank=True)
      finalizado_em = models.DateTimeField(null=True, blank=True)
      servicos_adicionais = models.ManyToManyField(ServicoAdicional)
      funcionarios = models.ManyToManyField(Funcionario, blank=True, related_name='servicos_realizados')

      class Meta:
          permissions = [
              ('can_cancel_servico', 'Pode cancelar serviço'),
              ('pode_ver_relatorio', 'Pode ver relatório financeiro'),
          ]

      def __str__(self) -> str:
          return self.titulo

      def save(self, *args, **kwargs):
            if not self.protocolo:
                self.protocolo = datetime.now().strftime('%d/%m/%Y-%H%M%S') + token_hex(16)

            if not self.identificador:
                self.identificador = token_urlsafe(16)

            super(Servico, self).save(*args, **kwargs)

      def preco_total(self):
          preco_total = Decimal('0')
          for categoria in self.categoria_manutencao.all():
              preco_total += categoria.preco

          if self.tipo_lavagem:
              preco_total += self.tipo_lavagem.preco

          for adicional in self.servicos_adicionais.all():
              preco_total += adicional.preco

          return preco_total

      def cancelar(self):
          if self.status != ChoicesStatusServico.EM_ANDAMENTO:
              return False, 'Esse serviço não pode mais ser cancelado.'

          self.status = ChoicesStatusServico.CANCELADO
          self.save()
          return True, None

      def finalizar(self):
          if self.status != ChoicesStatusServico.EM_ANDAMENTO:
              return False, 'Esse serviço não pode mais ser finalizado.'

          if not self.funcionarios.exists():
              return False, 'Não é possível finalizar um serviço sem funcionário responsável definido.'

          self.status = ChoicesStatusServico.FINALIZADO
          self.finalizado_em = timezone.now()
          self.save()
          return True, None

class FotoServico(models.Model):
    servico = models.ForeignKey(Servico, on_delete=models.CASCADE, related_name='fotos')
    imagem = models.ImageField(upload_to='servicos/fotos/')
    enviada_em = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f'Foto de {self.servico.titulo}'

class Agendamento(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='agendamentos')
    carro = models.ForeignKey(Carro, on_delete=models.SET_NULL, null=True, blank=True)
    data_hora = models.DateTimeField()
    observacoes = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['data_hora']

    def __str__(self) -> str:
        return f'{self.cliente} - {self.data_hora:%d/%m/%Y %H:%M}'
