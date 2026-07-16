from decimal import Decimal
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse
from django.utils import timezone

from clientes.models import Cliente, Carro
from .choices import ChoicesStatusServico
from .models import Servico, CategoriaManutencao, Funcionario, Agendamento

User = get_user_model()


class PrecoTotalTests(TestCase):
    def test_soma_categorias_em_decimal(self):
        cliente = Cliente.objects.create(nome='Carla', sobrenome='Dias', email='carla@teste.com', cpf='99988877766')
        categoria = CategoriaManutencao.objects.create(titulo='TO', preco=Decimal('150.50'))

        servico = Servico.objects.create(titulo='Troca de óleo', cliente=cliente)
        servico.categoria_manutencao.add(categoria)

        self.assertEqual(servico.preco_total(), Decimal('150.50'))
        self.assertIsInstance(servico.preco_total(), Decimal)


class CancelarFinalizarTests(TestCase):
    def setUp(self):
        self.cliente = Cliente.objects.create(nome='Diego', sobrenome='Melo', email='diego@teste.com', cpf='12312312312')
        self.servico = Servico.objects.create(titulo='Revisão', cliente=self.cliente)

    def test_nao_finaliza_sem_funcionario(self):
        sucesso, erro = self.servico.finalizar()

        self.assertFalse(sucesso)
        self.assertIsNotNone(erro)
        self.servico.refresh_from_db()
        self.assertEqual(self.servico.status, ChoicesStatusServico.EM_ANDAMENTO)

    def test_finaliza_com_funcionario(self):
        funcionario = Funcionario.objects.create(nome='Mecânico Teste')
        self.servico.funcionarios.add(funcionario)

        sucesso, erro = self.servico.finalizar()

        self.assertTrue(sucesso)
        self.assertIsNone(erro)
        self.servico.refresh_from_db()
        self.assertEqual(self.servico.status, ChoicesStatusServico.FINALIZADO)

    def test_nao_cancela_servico_ja_finalizado(self):
        funcionario = Funcionario.objects.create(nome='Mecânico Teste 2')
        self.servico.funcionarios.add(funcionario)
        self.servico.finalizar()

        sucesso, erro = self.servico.cancelar()

        self.assertFalse(sucesso)
        self.servico.refresh_from_db()
        self.assertEqual(self.servico.status, ChoicesStatusServico.FINALIZADO)

    def test_cancela_servico_em_andamento(self):
        sucesso, erro = self.servico.cancelar()

        self.assertTrue(sucesso)
        self.assertIsNone(erro)
        self.servico.refresh_from_db()
        self.assertEqual(self.servico.status, ChoicesStatusServico.CANCELADO)


class ConverterAgendamentoTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('atendente', password='senha123', is_staff=True)
        self.cliente = Cliente.objects.create(nome='Elis', sobrenome='Reg', email='elis@teste.com', cpf='32132132132')
        self.carro = Carro.objects.create(carro='HB20', placa='DEF5566', ano=2021, cliente=self.cliente)
        self.categoria = CategoriaManutencao.objects.create(titulo='TO', preco=Decimal('100.00'))
        self.agendamento = Agendamento.objects.create(
            cliente=self.cliente, carro=self.carro, data_hora=timezone.now() + timedelta(days=1)
        )
        self.client_app = Client()
        self.client_app.force_login(self.user)

    def test_form_pre_preenchido_a_partir_do_agendamento(self):
        response = self.client_app.get(reverse('novo_servico'), {'agendamento_id': self.agendamento.id})

        self.assertEqual(response.context['form'].initial.get('cliente'), self.cliente.id)
        self.assertIn(self.carro, response.context['form'].fields['carro'].queryset)

    def test_criar_servico_a_partir_de_agendamento_remove_agendamento(self):
        response = self.client_app.post(reverse('novo_servico'), {
            'agendamento_id': self.agendamento.id,
            'titulo': 'Revisão agendada',
            'cliente': self.cliente.id,
            'carro': self.carro.id,
            'categoria_manutencao': [self.categoria.id],
            'data_inicio': timezone.now().date().isoformat(),
            'data_entrega': (timezone.now().date() + timedelta(days=3)).isoformat(),
        })

        self.assertEqual(response.status_code, 302)
        self.assertFalse(Agendamento.objects.filter(id=self.agendamento.id).exists())
        self.assertTrue(Servico.objects.filter(titulo='Revisão agendada', cliente=self.cliente).exists())
