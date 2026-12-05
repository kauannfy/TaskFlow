from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from tarefas.models import Tarefa
from usuarios.permissions import usuario_gestor
from . import forms
from . import models


@login_required
@user_passes_test(usuario_gestor)
def listar_projetos(request):
    projetos = models.Projeto.objects.all()
    busca = request.GET.get('busca', '').strip()
    status = request.GET.get('status', '')
    ordem = request.GET.get('ordem', 'recentes')

    if busca:
        projetos = projetos.filter(nome__icontains=busca)
    if status:
        projetos = projetos.filter(status=status)
    if ordem == 'az':
        projetos = projetos.order_by('nome')
    else:
        ordem = 'recentes'
        projetos = projetos.order_by('-criado_em')

    paginator = Paginator(projetos, 5)
    numero = request.GET.get('page')
    page_obj = paginator.get_page(numero)

    return render(request, 'projetos/projeto_list.html', {
        'page_obj': page_obj,
        'busca': busca,
        'status_choices': models.Projeto.Status.choices,
        'f_status': status,
        'ordem': ordem,
    })


@login_required
@user_passes_test(usuario_gestor)
def detalhar_projeto(request, pk):
    projeto = get_object_or_404(models.Projeto, pk=pk)
    tarefas = projeto.tarefas.select_related('responsavel')
    colunas = [
        (rotulo, tarefas.filter(status=valor)) for valor, rotulo in Tarefa.Status.choices
    ]
    return render(request, 'projetos/projeto_detail.html', {
        'object': projeto,
        'colunas': colunas,
        'hoje': timezone.localdate(),
    })


@login_required
@user_passes_test(usuario_gestor)
def cadastrar_projeto(request):
    if request.method == 'POST':
        form = forms.ProjetoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Projeto criado com sucesso!')
            return redirect('projetos:projeto_lista')
    else:
        form = forms.ProjetoForm()
    return render(request, 'projetos/projeto_form.html', {'form': form})


@login_required
@user_passes_test(usuario_gestor)
def editar_projeto(request, pk):
    projeto = get_object_or_404(models.Projeto, pk=pk)
    if request.method == 'POST':
        form = forms.ProjetoForm(request.POST, instance=projeto)
        if form.is_valid():
            form.save()
            messages.success(request, 'Projeto atualizado com sucesso!')
            return redirect('projetos:projeto_lista')
    else:
        form = forms.ProjetoForm(instance=projeto)
    return render(request, 'projetos/projeto_form.html', {'form': form, 'projeto': projeto})


@login_required
@user_passes_test(usuario_gestor)
def excluir_projeto(request, pk):
    projeto = get_object_or_404(models.Projeto, pk=pk)
    if request.method == 'POST':
        projeto.delete()
        messages.success(request, 'Projeto excluído com sucesso!')
        return redirect('projetos:projeto_lista')
    return render(request, 'projetos/projeto_confirm_delete.html', {'object': projeto})