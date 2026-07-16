from django.urls import path
from . import views

urlpatterns = [
    path('', views.clientes, name='clientes'),
    path('atualiza-cliente/',views.att_cliente, name='att_cliente'),
    path('carros-do-cliente/', views.carros_do_cliente, name='carros_do_cliente'),
    path('editar-cliente/', views.editar_cliente, name='editar_cliente'),
    path('salvar-carro/', views.salvar_carro, name='salvar_carro'),
    path('excluir-carro/', views.excluir_carro, name='excluir_carro'),
    path('excluir-cliente/', views.excluir_cliente, name='excluir_cliente'),
]