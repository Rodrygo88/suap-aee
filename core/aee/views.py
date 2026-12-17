
from functools import wraps

from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q

from .models import Estudante
from .forms import EstudanteForm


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


@equipe_aee_obrigatoria
def listar_estudantes(request):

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

    pagina = request.GET.get('pagina')
    estudantes = paginator.get_page(pagina)

    return render(request, 'aee/listar.html', {
        'estudantes': estudantes,
    })


@equipe_aee_obrigatoria
def cadastrar_estudante(request):

    form = EstudanteForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            return redirect('listar_estudantes')

    return render(request, 'aee/form.html', {
        'form': form,
        'titulo': 'Cadastrar estudante',
    })


@equipe_aee_obrigatoria
def editar_estudante(request, id):

    estudante = get_object_or_404(
        Estudante,
        id=id
    )

    form = EstudanteForm(
        request.POST or None,
        instance=estudante
    )

    if request.method == 'POST':
        if form.is_valid():
            form.save()
            return redirect('listar_estudantes')

    return render(request, 'aee/form.html', {
        'form': form,
        'titulo': 'Editar estudante',
    })


@equipe_aee_obrigatoria
def inativar_estudante(request, id):

    estudante = get_object_or_404(
        Estudante,
        id=id
    )

    if request.method == 'POST':
        estudante.ativo = False
        estudante.save()

    return redirect('listar_estudantes')
