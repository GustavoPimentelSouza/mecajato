from django.forms import ModelForm
from .models import Cliente, Carro


class ClienteForm(ModelForm):
    class Meta:
        model = Cliente
        fields = ['nome', 'sobrenome', 'email', 'telefone', 'cpf']
        error_messages = {
            'cpf': {'unique': 'Já existe um cliente com esse CPF.'},
        }


class CarroForm(ModelForm):
    class Meta:
        model = Carro
        fields = ['carro', 'placa', 'ano']
        error_messages = {
            'placa': {'unique': 'Já existe um carro cadastrado com essa placa.'},
        }
