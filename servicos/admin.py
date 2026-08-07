from django.contrib import admin
from .models import Servico, CategoriaManutencao, TipoLavagem, ServicoAdicional, Cargo, Funcionario, FotoServico, Agendamento


class FotoServicoInline(admin.TabularInline):
    model = FotoServico
    extra = 1


class ServicoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'cliente', 'carro', 'status', 'data_entrega')
    list_filter = ('status',)
    search_fields = ('titulo', 'identificador', 'protocolo', 'carro__placa')
    inlines = [FotoServicoInline]


class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ('cliente', 'carro', 'data_hora')
    search_fields = ('cliente__nome', 'cliente__sobrenome', 'carro__placa')


class TipoLavagemAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'descricao', 'preco')


class FuncionarioAdmin(admin.ModelAdmin):
    list_display = ('nome', 'cargo', 'ativo')
    list_filter = ('cargo', 'ativo')


admin.site.register(CategoriaManutencao)
admin.site.register(TipoLavagem, TipoLavagemAdmin)
admin.site.register(Cargo)
admin.site.register(Funcionario, FuncionarioAdmin)
admin.site.register(Servico, ServicoAdmin)
admin.site.register(ServicoAdicional)
admin.site.register(Agendamento, AgendamentoAdmin)