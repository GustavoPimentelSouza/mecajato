from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from django.http import JsonResponse, Http404
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib import messages
from django.contrib.auth.decorators import permission_required
from .models import Cliente, Carro, registrar_log
from .forms import ClienteForm, CarroForm
import re
from django.core import serializers
import json


def normalizar_cpf(cpf):
    return re.sub(r'\D', '', cpf or '')


def normalizar_placa(placa):
    return re.sub(r'\s', '', placa or '').upper()


def buscar_ou_404(model, **kwargs):
    try:
        return get_object_or_404(model, **kwargs)
    except (ValueError, TypeError):
        raise Http404


def clientes(request):
    if request.method =="GET":
        clientes_list = Cliente.objects.filter(ativo=True)

        busca = request.GET.get('busca')
        clientes_busca = clientes_list.order_by('nome', 'sobrenome')
        if busca:
            clientes_busca = clientes_busca.filter(
                Q(nome__icontains=busca) | Q(sobrenome__icontains=busca) | Q(cpf__icontains=busca)
            )

        paginator = Paginator(clientes_busca, 20)
        pagina = paginator.get_page(request.GET.get('pagina'))

        contexto = {
            'clientes': clientes_list,
            'clientes_busca': pagina,
            'busca': busca or '',
            'aba': request.GET.get('aba', ''),
        }
        contexto.update(request.session.pop('form_erro', {}))
        return render(request, 'clientes.html', contexto)
    elif request.method == "POST":
        dados = request.POST.copy()
        dados['cpf'] = normalizar_cpf(dados.get('cpf'))
        cliente_form = ClienteForm(dados)

        carros = request.POST.getlist("carro")
        placas = request.POST.getlist("placa")
        anos = request.POST.getlist("ano")
        carro_forms = [
            CarroForm(data={'carro': carro, 'placa': normalizar_placa(placa), 'ano': ano})
            for carro, placa, ano in zip(carros, placas, anos)
        ]

        if not cliente_form.is_valid() or not all(f.is_valid() for f in carro_forms):
            for erros in cliente_form.errors.values():
                for erro in erros:
                    messages.error(request, erro)
            for form in carro_forms:
                for erros in form.errors.values():
                    for erro in erros:
                        messages.error(request, erro)

            request.session['form_erro'] = {
                'nome': dados.get('nome', ''),
                'sobrenome': dados.get('sobrenome', ''),
                'email': dados.get('email', ''),
                'telefone': dados.get('telefone', ''),
                'cpf': dados.get('cpf', ''),
                'carros': list(zip(carros, placas, anos)),
            }
            return redirect('clientes')

        cliente = cliente_form.save()
        for form in carro_forms:
            carro = form.save(commit=False)
            carro.cliente = cliente
            carro.save()

        messages.success(request, 'Cliente cadastrado com sucesso.')
        return redirect(reverse('clientes') + '?aba=3')

def att_cliente(request):
    id_cliente = request.POST.get("id_cliente")

    cliente = buscar_ou_404(Cliente, id=id_cliente, ativo=True)
    carros = Carro.objects.filter(cliente=cliente, ativo=True)

    cliente_json = json.loads(serializers.serialize('json', [cliente]))[0]
    carros_json = json.loads(serializers.serialize('json', carros))
    carros_json = [{'fields': carro['fields'], 'id': carro['pk']} for carro in carros_json]
    data = {'cliente': cliente_json, 'carros': carros_json}
    return JsonResponse(data)

def carros_do_cliente(request):
    id_cliente = request.GET.get("id_cliente")
    carros = Carro.objects.filter(cliente_id=id_cliente, ativo=True).order_by('carro')
    data = [{'id': carro.id, 'label': f'{carro.carro} - {carro.placa}'} for carro in carros]
    return JsonResponse({'carros': data})

def editar_cliente(request):
    id_cliente = request.POST.get("id_cliente")
    cliente = buscar_ou_404(Cliente, id=id_cliente, ativo=True)

    dados = request.POST.copy()
    dados['cpf'] = normalizar_cpf(dados.get('cpf'))

    form = ClienteForm(dados, instance=cliente)
    if not form.is_valid():
        primeiro_erro = next(iter(form.errors.values()))[0]
        return JsonResponse({"erro": primeiro_erro}, status=400)

    form.save()
    return JsonResponse({"status": "ok"})

def salvar_carro(request):
    id_cliente = request.POST.get("id_cliente")
    carro_id = request.POST.get("carro_id")
    cliente = buscar_ou_404(Cliente, id=id_cliente, ativo=True)

    dados = request.POST.copy()
    dados['placa'] = normalizar_placa(dados.get('placa'))

    if carro_id:
        carro = buscar_ou_404(Carro, id=carro_id, cliente=cliente)
        form = CarroForm(dados, instance=carro)
    else:
        form = CarroForm(dados)

    if not form.is_valid():
        primeiro_erro = next(iter(form.errors.values()))[0]
        return JsonResponse({"erro": primeiro_erro}, status=400)

    carro_obj = form.save(commit=False)
    carro_obj.cliente = cliente
    carro_obj.save()

    return JsonResponse({"status": "ok", "carro_id": carro_obj.id})

@permission_required('clientes.delete_carro', raise_exception=True)
def excluir_carro(request):
    id_cliente = request.POST.get("id_cliente")
    carro_id = request.POST.get("carro_id")

    carro = buscar_ou_404(Carro, id=carro_id, cliente_id=id_cliente)
    carro.ativo = False
    carro.save()

    registrar_log(
        request.user,
        'excluir_carro',
        f'Carro "{carro.carro}" (placa {carro.placa}) do cliente {carro.cliente} marcado como excluído.',
    )

    return JsonResponse({"status": "ok"})

@permission_required('clientes.delete_cliente', raise_exception=True)
def excluir_cliente(request):
    id_cliente = request.POST.get("id_cliente")

    cliente = buscar_ou_404(Cliente, id=id_cliente, ativo=True)
    cliente.ativo = False
    cliente.save()
    Carro.objects.filter(cliente=cliente).update(ativo=False)

    registrar_log(
        request.user,
        'excluir_cliente',
        f'Cliente "{cliente.nome} {cliente.sobrenome}" (CPF {cliente.cpf}) marcado como excluído.',
    )

    return JsonResponse({"status": "ok"})
