from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from tarefas.models import Tarefa
from . import forms
from . import models


def listar_projetos(request):
    projetos = models.Projeto.objects.all()
    status = request.GET.get('status', '')
    if status:
        projetos = projetos.filter(status=status)
    return render(request, 'projetos/projeto_list.html', {
        'projeto_list': projetos,
        'status_choices': models.Projeto.Status.choices,
        'f_status': status,
    })


def detalhar_projeto(request, pk):
    projeto = get_object_or_404(models.Projeto, pk=pk)
    tarefas = projeto.tarefas.select_related('responsavel')
    colunas = [
        (rotulo, tarefas.filter(status=valor)) for valor, rotulo in Tarefa.Status.choices
    ]
    return render(request, 'projetos/projeto_detail.html', {
        'projeto': projeto,
        'colunas': colunas,
        'hoje': timezone.localdate(),
    })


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


def excluir_projeto(request, pk):
    projeto = get_object_or_404(models.Projeto, pk=pk)
    if request.method == 'POST':
        projeto.delete()
        messages.success(request, 'Projeto excluído com sucesso!')
        return redirect('projetos:projeto_lista')
    return render(request, 'projetos/projeto_confirm_delete.html', {'projeto': projeto})