
from functools import wraps

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.core.exceptions import ValidationError
from django.db.models import Q, Count
from django.views.decorators.http import require_POST

from .models import Estudante, PEI, HistoricoPEI, Acompanhamento
from .forms import (
    EstudanteForm,
    PEIForm,
    DevolucaoPEIForm,
    PEIEdicaoForm,
    AcompanhamentoForm,
)


def equipe_aee_obrigatoria(view):
    @wraps(view)
    @login_required
    def verificar(request, *args, **kwargs):
        if not request.user.groups.filter(
            name='equipe_aee'
        ).exists():
            return HttpResponseForbidden('Acesso negado.')

        return view(request, *args, **kwargs)

    return verificar


def coordenacao_obrigatoria(view):
    @wraps(view)
    @login_required
    def verificar(request, *args, **kwargs):
        if not request.user.groups.filter(
            name='coordenacao_aee'
        ).exists():
            return HttpResponseForbidden('Acesso negado.')

        return view(request, *args, **kwargs)

    return verificar


@login_required
def listar_estudantes(request):
    if not request.user.groups.filter(
        name='equipe_aee'
    ).exists():
        return HttpResponseForbidden('Acesso negado.')

    estudantes = Estudante.objects.filter(ativo=True)

    busca = request.GET.get('busca', '').strip()
    necessidade = request.GET.get('necessidade', '').strip()

    if busca:
        estudantes = estudantes.filter(
            Q(nome__icontains=busca) |
            Q(matricula__icontains=busca)
        )

    if necessidade:
        estudantes = estudantes.filter(
            necessidade=necessidade
        )

    paginator = Paginator(estudantes, 10)
    estudantes = paginator.get_page(request.GET.get('pagina'))

    return render(request, 'aee/listar.html', {
        'estudantes': estudantes,
    })


@equipe_aee_obrigatoria
def cadastrar_estudante(request):
    form = EstudanteForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('listar_estudantes')

    return render(request, 'aee/form.html', {
        'form': form,
        'titulo': 'Cadastrar estudante',
    })


@equipe_aee_obrigatoria
def editar_estudante(request, id):
    estudante = get_object_or_404(Estudante, id=id)
    form = EstudanteForm(request.POST or None, instance=estudante)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('listar_estudantes')

    return render(request, 'aee/form.html', {
        'form': form,
        'titulo': 'Editar estudante',
    })


@equipe_aee_obrigatoria
def inativar_estudante(request, id):
    estudante = get_object_or_404(Estudante, id=id)

    if request.method == 'POST':
        estudante.ativo = False
        estudante.save()

    return redirect('listar_estudantes')


@equipe_aee_obrigatoria
def criar_pei(request):
    form = PEIForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        pei = form.save(commit=False)
        pei.autor = request.user
        pei.situacao = 'RASCUNHO'
        pei.versao = 1

        try:
            pei.save()
            return redirect('listar_peis')
        except ValidationError as erro:
            form.add_error(None, erro)

    return render(request, 'aee/pei_form.html', {
        'form': form,
        'titulo': 'Criar PEI',
    })


@login_required
def listar_peis(request):
    autorizado = request.user.groups.filter(
        name__in=['equipe_aee', 'coordenacao_aee']
    ).exists()

    if not autorizado:
        return HttpResponseForbidden('Acesso negado.')

    peis = PEI.objects.select_related(
        'estudante', 'autor'
    ).order_by('-periodo', '-versao')

    return render(request, 'aee/pei_listar.html', {
        'peis': peis,
    })


@equipe_aee_obrigatoria
@require_POST
def enviar_pei_analise(request, id):
    pei = get_object_or_404(PEI, id=id)

    if pei.situacao not in ['RASCUNHO', 'DEVOLVIDO']:
        return HttpResponseForbidden(
            'Este PEI não pode ser enviado para análise.'
        )

    situacao_anterior = pei.situacao
    pei.situacao = 'EM_ANALISE'
    pei.save()

    HistoricoPEI.objects.create(
        pei=pei,
        situacao_anterior=situacao_anterior,
        situacao_nova='EM_ANALISE',
        usuario=request.user,
        justificativa=''
    )

    return redirect('listar_peis')


@coordenacao_obrigatoria
@require_POST
def aprovar_pei(request, id):
    pei = get_object_or_404(PEI, id=id)

    if pei.situacao != 'EM_ANALISE':
        return HttpResponseForbidden(
            'Somente PEIs em análise podem ser aprovados.'
        )

    situacao_anterior = pei.situacao
    pei.situacao = 'APROVADO'
    pei.save()

    HistoricoPEI.objects.create(
        pei=pei,
        situacao_anterior=situacao_anterior,
        situacao_nova='APROVADO',
        usuario=request.user,
        justificativa=''
    )

    return redirect('listar_peis')


@coordenacao_obrigatoria
def devolver_pei(request, id):
    pei = get_object_or_404(PEI, id=id)

    if pei.situacao != 'EM_ANALISE':
        return HttpResponseForbidden(
            'Somente PEIs em análise podem ser devolvidos.'
        )

    form = DevolucaoPEIForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        situacao_anterior = pei.situacao
        justificativa = form.cleaned_data['justificativa']

        pei.situacao = 'DEVOLVIDO'
        pei.save()

        HistoricoPEI.objects.create(
            pei=pei,
            situacao_anterior=situacao_anterior,
            situacao_nova='DEVOLVIDO',
            usuario=request.user,
            justificativa=justificativa
        )

        return redirect('listar_peis')

    return render(request, 'aee/pei_devolver.html', {
        'form': form,
        'pei': pei,
    })


@equipe_aee_obrigatoria
def editar_pei(request, id):
    pei = get_object_or_404(PEI, id=id)

    if pei.situacao not in ['RASCUNHO', 'DEVOLVIDO']:
        return HttpResponseForbidden(
            'Este PEI não pode ser editado.'
        )

    form = PEIEdicaoForm(request.POST or None, instance=pei)

    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('listar_peis')

    return render(request, 'aee/pei_editar.html', {
        'form': form,
        'pei': pei,
    })


@equipe_aee_obrigatoria
@require_POST
def criar_nova_versao(request, id):
    pei = get_object_or_404(PEI, id=id)

    if pei.situacao != 'APROVADO':
        return HttpResponseForbidden(
            'Somente PEIs aprovados podem gerar nova versão.'
        )

    nova_versao = PEI(
        estudante=pei.estudante,
        periodo=pei.periodo,
        objetivos=pei.objetivos,
        adaptacoes=pei.adaptacoes,
        situacao='RASCUNHO',
        versao=pei.versao + 1,
        autor=request.user,
    )

    try:
        nova_versao.save()
    except ValidationError as erro:
        return HttpResponseForbidden(str(erro))

    return redirect('listar_peis')


@equipe_aee_obrigatoria
def cadastrar_acompanhamento(request):
    form = AcompanhamentoForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        acompanhamento = form.save(commit=False)
        acompanhamento.autor = request.user

        try:
            acompanhamento.save()
            return redirect(
                'listar_acompanhamentos',
                id=acompanhamento.estudante.id
            )
        except ValidationError as erro:
            form.add_error(None, erro)

    return render(request, 'aee/acompanhamento_form.html', {
        'form': form,
        'titulo': 'Cadastrar acompanhamento',
    })


@login_required
def listar_acompanhamentos(request, id):
    estudante = get_object_or_404(Estudante, id=id)

    eh_equipe = request.user.groups.filter(
        name='equipe_aee'
    ).exists()

    if eh_equipe:
        acompanhamentos = Acompanhamento.objects.filter(
            estudante=estudante
        ).select_related('autor').order_by('-data')

        return render(request, 'aee/acompanhamento_listar.html', {
            'estudante': estudante,
            'acompanhamentos': acompanhamentos,
            'eh_equipe': True,
        })

    eh_docente_vinculado = estudante.docentes.filter(
        id=request.user.id
    ).exists()

    if not eh_docente_vinculado:
        return HttpResponseForbidden('Acesso negado.')

    acompanhamentos = Acompanhamento.objects.filter(
        estudante=estudante
    ).order_by('-data').values(
        'data',
        'orientacao_pedagogica',
        'autor__username',
    )

    return render(request, 'aee/acompanhamento_listar.html', {
        'estudante': estudante,
        'acompanhamentos': acompanhamentos,
        'eh_equipe': False,
    })


@login_required
def painel_equipe(request):
    autorizado = request.user.groups.filter(
        name__in=['equipe_aee', 'coordenacao_aee']
    ).exists()

    if not autorizado:
        return HttpResponseForbidden('Acesso negado.')

    estudantes = Estudante.objects.filter(
        ativo=True,
        acompanhamentos__isnull=False
    ).annotate(
        total_acompanhamentos=Count('acompanhamentos')
    ).distinct().order_by('nome')

    return render(request, 'aee/painel_equipe.html', {
        'estudantes': estudantes,
    })
