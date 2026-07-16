from django.core.exceptions import ValidationError
from django.forms import ModelForm, CheckboxSelectMultiple, DateInput, DateTimeInput
from django.utils import timezone
from .models import Servico, CategoriaManutencao, Funcionario, ServicoAdicional, Agendamento, FotoServico
from clientes.models import Carro, Cliente

TAMANHO_MAXIMO_FOTO = 5 * 1024 * 1024

class FormServico(ModelForm):
    class Meta:
        model = Servico
        exclude = ['status', 'protocolo', 'identificador', 'servicos_adicionais', 'finalizado_em']
        widgets = {
            'categoria_manutencao': CheckboxSelectMultiple,
            'funcionarios': CheckboxSelectMultiple,
            'data_inicio': DateInput(attrs={'type': 'date'}),
            'data_entrega': DateInput(attrs={'type': 'date'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        data_inicio = cleaned_data.get('data_inicio')
        data_entrega = cleaned_data.get('data_entrega')

        if data_inicio and data_entrega and data_entrega < data_inicio:
            raise ValidationError('A data de entrega não pode ser anterior à data de início.')

        if not cleaned_data.get('categoria_manutencao') and not cleaned_data.get('tipo_lavagem'):
            raise ValidationError('Escolha ao menos uma categoria de manutenção ou um tipo de lavagem.')

        return cleaned_data

    def __init__(self, *args, **Kwargs ):
        super().__init__(*args, **Kwargs)
        for field in self.fields:
            if field in ('categoria_manutencao', 'funcionarios'):
                continue
            self.fields[field].widget.attrs.update({'class': 'form-control'})
            self.fields[field].widget.attrs.update({'placeholder': field})

        self.fields['cliente'].queryset = Cliente.objects.filter(ativo=True)
        self.fields['funcionarios'].queryset = Funcionario.objects.filter(ativo=True)

        cliente_id = self.data.get('cliente') if self.is_bound else self.initial.get('cliente')
        if cliente_id:
            self.fields['carro'].queryset = Carro.objects.filter(cliente_id=cliente_id, ativo=True)
        else:
            self.fields['carro'].queryset = Carro.objects.none()


        choices = list()
        for i, j in self.fields['categoria_manutencao'].choices:
            categoria = CategoriaManutencao.objects.get(titulo=j)
            choices.append((i, categoria.get_titulo_display()))


        self.fields['categoria_manutencao'].choices = choices

class FormServicoAdicional(ModelForm):
    class Meta:
        model = ServicoAdicional
        fields = ['titulo', 'descricao', 'preco']

class FormAgendamento(ModelForm):
    class Meta:
        model = Agendamento
        fields = ['cliente', 'carro', 'data_hora', 'observacoes']
        widgets = {
            'data_hora': DateTimeInput(attrs={'type': 'datetime-local'}),
        }

    def clean_data_hora(self):
        data_hora = self.cleaned_data['data_hora']
        if data_hora < timezone.now():
            raise ValidationError('A data do agendamento não pode ser no passado.')
        return data_hora

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields:
            self.fields[field].widget.attrs.update({'class': 'form-control'})

        self.fields['cliente'].queryset = Cliente.objects.filter(ativo=True)

        if self.is_bound and self.data.get('cliente'):
            self.fields['carro'].queryset = Carro.objects.filter(cliente_id=self.data.get('cliente'), ativo=True)
        else:
            self.fields['carro'].queryset = Carro.objects.none()

class FormFotoServico(ModelForm):
    class Meta:
        model = FotoServico
        fields = ['imagem']

    def clean_imagem(self):
        imagem = self.cleaned_data['imagem']
        if imagem.size > TAMANHO_MAXIMO_FOTO:
            raise ValidationError('A foto não pode passar de 5MB.')
        return imagem