from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.test import TestCase, Client
from django.urls import reverse

from .models import Cliente, Carro
from .views import normalizar_cpf

User = get_user_model()


class NormalizarCpfTests(TestCase):
    def test_remove_pontuacao(self):
        self.assertEqual(normalizar_cpf('123.456.789-01'), '12345678901')

    def test_none_vira_string_vazia(self):
        self.assertEqual(normalizar_cpf(None), '')


class CadastroClienteTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('atendente', password='senha123', is_staff=True)
        self.client_app = Client()
        self.client_app.force_login(self.user)

    def test_nao_permite_cpf_duplicado(self):
        Cliente.objects.create(nome='Ana', sobrenome='Silva', email='ana@teste.com', cpf='11122233344')

        self.client_app.post(reverse('clientes'), {
            'nome': 'Outra',
            'sobrenome': 'Pessoa',
            'email': 'outra@teste.com',
            'cpf': '111.222.333-44',
        })

        self.assertEqual(Cliente.objects.filter(cpf='11122233344').count(), 1)

    def test_cadastro_valido_cria_cliente(self):
        self.client_app.post(reverse('clientes'), {
            'nome': 'Fernanda',
            'sobrenome': 'Souza',
            'email': 'fernanda@teste.com',
            'cpf': '444.555.666-77',
        })

        self.assertTrue(Cliente.objects.filter(cpf='44455566677').exists())

    def test_nao_permite_placa_duplicada(self):
        dono = Cliente.objects.create(nome='Ana', sobrenome='Silva', email='ana@teste.com', cpf='11122233344')
        Carro.objects.create(carro='Onix', placa='ABC1234', ano=2020, cliente=dono)

        response = self.client_app.post(reverse('clientes'), {
            'nome': 'Outra',
            'sobrenome': 'Pessoa',
            'email': 'outra@teste.com',
            'cpf': '999.888.777-66',
            'carro': 'Gol',
            'placa': 'ABC1234',
            'ano': '2019',
        })

        self.assertEqual(response.status_code, 302)
        self.assertFalse(Cliente.objects.filter(cpf='99988877766').exists())
        self.assertEqual(Carro.objects.filter(placa='ABC1234').count(), 1)

    def test_nao_permite_ano_invalido(self):
        response = self.client_app.post(reverse('clientes'), {
            'nome': 'Carla',
            'sobrenome': 'Lima',
            'email': 'carla@teste.com',
            'cpf': '222.333.444-55',
            'carro': 'Civic',
            'placa': 'XYZ9876',
            'ano': 'não é um ano',
        })

        self.assertEqual(response.status_code, 302)
        self.assertFalse(Cliente.objects.filter(cpf='22233344455').exists())


class ExcluirClienteTests(TestCase):
    def setUp(self):
        self.cliente = Cliente.objects.create(nome='Bruno', sobrenome='Costa', email='bruno@teste.com', cpf='55566677788')
        self.carro = Carro.objects.create(carro='Onix', placa='ABC1234', ano=2020, cliente=self.cliente)

        gerentes = Group.objects.create(name='Gerentes de teste')
        gerentes.permissions.add(Permission.objects.get(content_type__app_label='clientes', codename='delete_cliente'))

        self.gerente = User.objects.create_user('gerente', password='senha123', is_staff=True)
        self.gerente.groups.add(gerentes)

        self.client_app = Client()
        self.client_app.force_login(self.gerente)

    def test_exclusao_e_soft_delete(self):
        self.client_app.post(reverse('excluir_cliente'), {'id_cliente': self.cliente.id})

        self.cliente.refresh_from_db()
        self.carro.refresh_from_db()

        self.assertFalse(self.cliente.ativo)
        self.assertFalse(self.carro.ativo)
        self.assertTrue(Cliente.objects.filter(id=self.cliente.id).exists())

    def test_cliente_excluido_some_da_listagem(self):
        self.client_app.post(reverse('excluir_cliente'), {'id_cliente': self.cliente.id})

        response = self.client_app.get(reverse('clientes'))

        self.assertNotIn(self.cliente, response.context['clientes'])

    def test_sem_permissao_nao_consegue_excluir(self):
        atendente = User.objects.create_user('atendente2', password='senha123', is_staff=True)
        client_sem_permissao = Client()
        client_sem_permissao.force_login(atendente)

        response = client_sem_permissao.post(reverse('excluir_cliente'), {'id_cliente': self.cliente.id})

        self.assertEqual(response.status_code, 403)
        self.cliente.refresh_from_db()
        self.assertTrue(self.cliente.ativo)
