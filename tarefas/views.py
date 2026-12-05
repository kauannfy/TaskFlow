from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme

from projetos.models import Projeto
from . import models
from .forms import TarefaForm


@login_required
def tarefa_lista_view(request):
    tarefas = models.Tarefa.objects.select_related('projeto', 'responsavel')
    projeto = request.GET.get('projeto', '')
    status = request.GET.get('status', '')
    prioridade = request.GET.get('prioridade', '')

    if projeto.isdigit():
        tarefas = tarefas.filter(projeto_id=projeto)
    if status:
        tarefas = tarefas.filter(status=status)
    if prioridade:
        tarefas = tarefas.filter(prioridade=prioridade)

    context = {
        'object_list': tarefas,
        'projetos': Projeto.objects.all(),
        'status_choices': models.Tarefa.Status.choices,
        'prioridade_choices': models.Tarefa.Prioridade.choices,
        'f_projeto': projeto,
        'f_status': status,
        'f_prioridade': prioridade,
        'hoje': timezone.localdate(),
    }
    return render(request, 'tarefas/tarefa_list.html', context)


@login_required
def tarefa_nova_view(request):
    initial = {}
    projeto = request.GET.get('projeto')
    if projeto:
        initial['projeto'] = projeto

    if request.method == 'POST':
        form = TarefaForm(request.POST)
        if form.is_valid():
            tarefa = form.save()
            messages.success(request, 'Tarefa criada com sucesso!')
            return redirect('projetos:projeto_detalhe', pk=tarefa.projeto_id)
    else:
        form = TarefaForm(initial=initial)

    return render(request, 'tarefas/tarefa_form.html', {'form': form})


@login_required
def tarefa_editar_view(request, pk):
    tarefa = get_object_or_404(models.Tarefa, pk=pk)

    if request.method == 'POST':
        form = TarefaForm(request.POST, instance=tarefa)
        if form.is_valid():
            tarefa = form.save()
            messages.success(request, 'Tarefa atualizada com sucesso!')
            return redirect('projetos:projeto_detalhe', pk=tarefa.projeto_id)
    else:
        form = TarefaForm(instance=tarefa)

    return render(request, 'tarefas/tarefa_form.html', {'form': form})


@login_required
def tarefa_excluir_view(request, pk):
    tarefa = get_object_or_404(models.Tarefa, pk=pk)
    projeto_id = tarefa.projeto_id
    candidatos = (
        request.GET.get('next'),
        request.META.get('HTTP_REFERER'),
    )
    cancel_url = next(
        (
            url for url in candidatos
            if url and url_has_allowed_host_and_scheme(
                url,
                allowed_hosts={request.get_host()},
                require_https=request.is_secure(),
            )
        ),
        reverse('projetos:projeto_detalhe', args=[projeto_id]),
    )

    if request.method == 'POST':
        tarefa.delete()
        messages.success(request, 'Tarefa excluída com sucesso!')
        return redirect('projetos:projeto_detalhe', pk=projeto_id)

    return render(
        request,
        'tarefas/tarefa_confirm_delete.html',
        {'object': tarefa, 'cancel_url': cancel_url},
    )
