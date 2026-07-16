from django.contrib import admin
from .models import Cliente, Carro, LogAuditoria


class CarroInline(admin.TabularInline):
    model = Carro
    extra = 1


class ClienteAdmin(admin.ModelAdmin):
    list_display = ('nome', 'sobrenome', 'email', 'cpf', 'ativo')
    list_filter = ('ativo',)
    search_fields = ('nome', 'sobrenome', 'cpf', 'email')
    inlines = [CarroInline]


class CarroAdmin(admin.ModelAdmin):
    list_display = ('carro', 'placa', 'ano', 'cliente', 'ativo')
    list_filter = ('ano', 'ativo')
    search_fields = ('carro', 'placa')


class LogAuditoriaAdmin(admin.ModelAdmin):
    list_display = ('criado_em', 'usuario', 'acao', 'descricao')
    list_filter = ('acao',)
    search_fields = ('descricao', 'usuario__username')

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


admin.site.register(Cliente, ClienteAdmin)
admin.site.register(Carro, CarroAdmin)
admin.site.register(LogAuditoria, LogAuditoriaAdmin)
