from django.urls import path
from . import views

urlpatterns = [
    path('novo_servico/', views.novo_servico, name="novo_servico"),
    path('listar_servico/', views.listar_servico, name="listar_servico"),
    path('servico/<str:identificador>', views.servico, name="servico"),
    path('editar_servico/<str:identificador>/', views.editar_servico, name="editar_servico"),
    path('acompanhar/<str:identificador>/', views.acompanhar, name="acompanhar"),
    path('gerar_os/<str:identificador>/', views.gerar_os, name="gerar_os"),
    path('servico_adicional/<str:identificador>/', views.servico_adicional, name="servico_adicional"),
    path('adicionar_foto/<str:identificador>/', views.adicionar_foto, name="adicionar_foto"),
    path('marcar_pago/<str:identificador>/', views.marcar_pago, name="marcar_pago"),
    path('agenda/', views.agenda, name="agenda"),
    path('excluir_agendamento/<int:agendamento_id>/', views.excluir_agendamento, name="excluir_agendamento"),
    path('historico/', views.historico, name="historico"),
    path('buscar_placa/', views.buscar_placa, name="buscar_placa"),
    path('cancelar_servico/<str:identificador>/', views.cancelar_servico, name="cancelar_servico"),
    path('finalizar_servico/<str:identificador>/', views.finalizar_servico, name="finalizar_servico"),
    path('relatorio/', views.relatorio, name="relatorio"),
]