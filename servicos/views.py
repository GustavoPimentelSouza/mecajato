import re
from datetime import date, datetime, timedelta
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib import messages
from django.contrib.auth.decorators import permission_required, login_not_required
from django.core.paginator import Paginator
from django.db.models import Q, Count
from .forms import FormServico, FormServicoAdicional, FormAgendamento, FormFotoServico
from django.http import FileResponse
from .models import Servico, Agendamento
from .choices import ChoicesStatusServico
from clientes.models import Cliente, Carro, registrar_log
from fpdf import FPDF
from io import BytesIO

def novo_servico(request):
    agendamento_id = request.GET.get('agendamento_id') or request.POST.get('agendamento_id')
    agendamento = get_object_or_404(Agendamento, id=agendamento_id) if agendamento_id else None

    if request.method == "POST":
        form = FormServico(request.POST)
        if form.is_valid():
            servico = form.save()
            if agendamento:
                agendamento.delete()
            messages.success(request, 'Serviço criado com sucesso.')
            return redirect('novo_servico')
    else:
        initial = {}
        if agendamento:
            initial['cliente'] = agendamento.cliente_id
            if agendamento.carro_id:
                initial['carro'] = agendamento.carro_id
        form = FormServico(initial=initial)

    return render(request, 'novo_servico.html', {'form': form, 'agendamento': agendamento})

def listar_servico(request):
    if request.method == "GET":
        servicos = Servico.objects.all().order_by('-id').prefetch_related('categoria_manutencao', 'servicos_adicionais')

        busca = request.GET.get('busca')
        if busca:
            servicos = servicos.filter(
                Q(titulo__icontains=busca) | Q(cliente__nome__icontains=busca) | Q(cliente__sobrenome__icontains=busca)
            )

        status = request.GET.get('status')
        if status:
            servicos = servicos.filter(status=status)

        paginator = Paginator(servicos, 20)
        pagina = paginator.get_page(request.GET.get('pagina'))

        return render(request, 'listar_servico.html', {
            'servicos': pagina,
            'busca': busca or '',
            'status': status or '',
            'status_choices': ChoicesStatusServico.choices,
            'hoje': date.today(),
        })


def servico(request, identificador):
    servico = get_object_or_404(Servico, identificador=identificador)
    return render(request, 'servico.html', {'servico': servico})


@login_not_required
def acompanhar(request, identificador):
    servico = get_object_or_404(
        Servico.objects.prefetch_related('categoria_manutencao', 'servicos_adicionais', 'fotos'),
        identificador=identificador,
    )
    return render(request, 'acompanhar.html', {'servico': servico})


def gerar_os(request, identificador):
    servico = get_object_or_404(Servico, identificador=identificador)

    pdf = FPDF()
    pdf.add_page()

    pdf.set_font('Helvetica', 'B', 12)

    pdf.set_fill_color(240,240,240)
    pdf.cell(35, 10, 'Cliente:', 1, 0, 'L', 1)
    nome_cliente = servico.cliente.nome if servico.cliente else 'Cliente removido'
    pdf.cell(0, 10, f'{nome_cliente}', 1, 1, 'L', 1)

    categorias_manutencao = servico.categoria_manutencao.all()
    if categorias_manutencao:
        pdf.cell(35, 10, 'Manutenções:' , 1, 0, 'L', 1)
        for i, manutencao in enumerate(categorias_manutencao):
            pdf.cell(0,10, f'- {manutencao.get_titulo_display()}', 1, 1, 'L', 1)
            if not i == len(categorias_manutencao) - 1:
                pdf.cell(35, 10, '',  0, 0)

    if servico.tipo_lavagem:
        pdf.cell(35, 10, 'Lavagem:', 1, 0, 'L', 1)
        pdf.cell(0, 10, f'{servico.tipo_lavagem.get_titulo_display()} (R$ {servico.tipo_lavagem.preco})', 1, 1, 'L', 1)

    servicos_adicionais = servico.servicos_adicionais.all()
    if servicos_adicionais:
        pdf.cell(35, 10, 'Adicionais:', 1, 0, 'L', 1)
        for i, adicional in enumerate(servicos_adicionais):
            pdf.cell(0, 10, f'- {adicional.titulo} (R$ {adicional.preco})', 1, 1, 'L', 1)
            if not i == len(servicos_adicionais) - 1:
                pdf.cell(35, 10, '', 0, 0)

    funcionarios = servico.funcionarios.all()
    if funcionarios:
        pdf.cell(35, 10, 'Funcionários:', 1, 0, 'L', 1)
        nomes = ', '.join(funcionario.nome for funcionario in funcionarios)
        pdf.cell(0, 10, nomes, 1, 1, 'L', 1)

    pdf.cell(35, 10, 'Data de início:', 1, 0, 'L', 1)
    pdf.cell(0, 10, f'{servico.data_inicio}', 1, 1, 'L' ,1)
    pdf.cell(35, 10, 'Data de entrega:', 1, 0, 'L', 1)
    pdf.cell(0, 10, f'{servico.data_entrega}', 1, 1, 'L' ,1)
    pdf.cell(35, 10, 'Protocolo:', 1, 0, 'L', 1)
    pdf.cell(0, 10, f'{servico.protocolo}', 1, 1, 'L' ,1)
    pdf.cell(35, 10, 'Total:', 1, 0, 'L', 1)
    pdf.cell(0, 10, f'R$ {servico.preco_total()}', 1, 1, 'L' ,1)

    pdf_bytes = BytesIO(pdf.output())

    return FileResponse(pdf_bytes, as_attachment=True, filename=f"os--{servico.protocolo}.pdf")

def servico_adicional(request, identificador):
    servico = get_object_or_404(Servico, identificador=identificador)

    if request.method == "POST":
        form = FormServicoAdicional(request.POST)

        if form.is_valid():
            servico_adicional = form.save()
            servico.servicos_adicionais.add(servico_adicional)
        else:
            messages.error(request, 'Não foi possível salvar o serviço adicional. Confira os dados e tente novamente.')

    return redirect('servico', identificador=identificador)

def adicionar_foto(request, identificador):
    servico = get_object_or_404(Servico, identificador=identificador)

    if request.method == "POST":
        form = FormFotoServico(request.POST, request.FILES)

        if form.is_valid():
            foto = form.save(commit=False)
            foto.servico = servico
            foto.save()
        else:
            erros = ' '.join(erro for lista in form.errors.values() for erro in lista)
            messages.error(request, erros or 'Não foi possível enviar a foto.')

    return redirect('servico', identificador=identificador)

@permission_required('servicos.can_cancel_servico', raise_exception=True)
def cancelar_servico(request, identificador):
    servico = get_object_or_404(Servico, identificador=identificador)

    if request.method == "POST":
        sucesso, erro = servico.cancelar()
        if sucesso:
            messages.success(request, 'Serviço cancelado.')
            registrar_log(request.user, 'cancelar_servico', f'Serviço "{servico.titulo}" ({servico.identificador}) cancelado.')
        else:
            messages.error(request, erro)

    return redirect('servico', identificador=identificador)

def finalizar_servico(request, identificador):
    servico = get_object_or_404(Servico, identificador=identificador)

    if request.method == "POST":
        sucesso, erro = servico.finalizar()
        if sucesso:
            messages.success(request, 'Serviço marcado como finalizado.')
        else:
            messages.error(request, erro)

    return redirect('listar_servico')

def pagina_inicial(request):
    hoje = date.today()
    inicio_semana = hoje - timedelta(days=hoje.weekday())

    clientes_novos_semana = Cliente.objects.filter(criado_em__date__gte=inicio_semana).count()

    servicos_finalizados_semana = (
        Servico.objects
        .filter(status=ChoicesStatusServico.FINALIZADO, finalizado_em__date__gte=inicio_semana)
        .prefetch_related('categoria_manutencao', 'servicos_adicionais')
    )
    faturamento_semana = sum((s.preco_total() for s in servicos_finalizados_semana), Decimal('0'))

    context = {
        'total_clientes': Cliente.objects.filter(ativo=True).count(),
        'servicos_em_andamento': Servico.objects.filter(status=ChoicesStatusServico.EM_ANDAMENTO).count(),
        'servicos_finalizados': Servico.objects.filter(status=ChoicesStatusServico.FINALIZADO).count(),
        'agendamentos_hoje': Agendamento.objects.filter(data_hora__date=hoje).order_by('data_hora'),
        'clientes_novos_semana': clientes_novos_semana,
        'faturamento_semana': faturamento_semana,
    }
    return render(request, 'pagina_inicial.html', context)

def agenda(request):
    if request.method == "POST":
        form = FormAgendamento(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Agendamento criado.')
            return redirect('agenda')
        messages.error(request, 'Não foi possível criar o agendamento. Confira os dados.')
    else:
        form = FormAgendamento()

    agendamentos = Agendamento.objects.filter(data_hora__gte=datetime.now())

    return render(request, 'agenda.html', {
        'agendamentos': agendamentos,
        'form': form,
    })

def excluir_agendamento(request, agendamento_id):
    agendamento = get_object_or_404(Agendamento, id=agendamento_id)

    if request.method == "POST":
        agendamento.delete()
        messages.success(request, 'Agendamento removido.')

    return redirect('agenda')

def historico(request):
    clientes = Cliente.objects.filter(ativo=True)
    cliente_selecionado = None
    carros_cliente = None
    carro_selecionado = None
    servicos = None

    cliente_id = request.GET.get('cliente')
    carro_id = request.GET.get('carro')

    if cliente_id:
        cliente_selecionado = get_object_or_404(Cliente, id=cliente_id, ativo=True)
        carros_cliente = Carro.objects.filter(cliente=cliente_selecionado, ativo=True)

        servicos = (
            Servico.objects
            .filter(cliente=cliente_selecionado, status=ChoicesStatusServico.FINALIZADO)
            .prefetch_related('fotos', 'categoria_manutencao', 'servicos_adicionais')
            .order_by('-data_entrega')
        )

        if carro_id:
            carro_selecionado = get_object_or_404(Carro, id=carro_id, cliente=cliente_selecionado, ativo=True)
            servicos = servicos.filter(carro=carro_selecionado)

    return render(request, 'historico.html', {
        'clientes': clientes,
        'cliente_selecionado': cliente_selecionado,
        'carros_cliente': carros_cliente,
        'carro_selecionado': carro_selecionado,
        'servicos': servicos,
    })

def buscar_placa(request):
    placa = re.sub(r'[^A-Za-z0-9]', '', request.GET.get('placa', '')).upper()

    if not placa:
        return redirect('pagina_inicial')

    carro = Carro.objects.filter(placa__iexact=placa, ativo=True).first()

    if not carro:
        messages.error(request, 'Nenhum carro encontrado com essa placa.')
        return redirect('pagina_inicial')

    return redirect(f"{reverse('historico')}?cliente={carro.cliente_id}&carro={carro.id}")

@permission_required('servicos.pode_ver_relatorio', raise_exception=True)
def relatorio(request):
    hoje = date.today()
    inicio_padrao = hoje.replace(day=1)

    data_inicio = request.GET.get('data_inicio') or inicio_padrao.isoformat()
    data_fim = request.GET.get('data_fim') or hoje.isoformat()

    finalizados = (
        Servico.objects
        .filter(status=ChoicesStatusServico.FINALIZADO, finalizado_em__date__gte=data_inicio, finalizado_em__date__lte=data_fim)
        .prefetch_related('categoria_manutencao', 'servicos_adicionais')
    )

    nao_finalizados_periodo = (
        Servico.objects
        .filter(data_entrega__gte=data_inicio, data_entrega__lte=data_fim)
        .exclude(status=ChoicesStatusServico.FINALIZADO)
    )

    faturamento_total = Decimal('0')
    contagem_categorias = {}

    for servico in finalizados:
        total = servico.preco_total()
        faturamento_total += total

        for categoria in servico.categoria_manutencao.all():
            titulo = categoria.get_titulo_display()
            contagem_categorias[titulo] = contagem_categorias.get(titulo, 0) + 1

    contagem_status = list(nao_finalizados_periodo.values('status').annotate(total=Count('id')))
    if finalizados.exists():
        contagem_status.append({'status': ChoicesStatusServico.FINALIZADO, 'total': finalizados.count()})

    return render(request, 'relatorio.html', {
        'data_inicio': data_inicio,
        'data_fim': data_fim,
        'faturamento_total': faturamento_total,
        'contagem_categorias': sorted(contagem_categorias.items(), key=lambda item: -item[1]),
        'contagem_status': contagem_status,
    })