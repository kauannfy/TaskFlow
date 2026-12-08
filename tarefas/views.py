from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from projetos.models import Projeto
from usuarios.permissions import usuario_gestor
from . import forms
from . import models


@login_required
def tarefa_lista_view(request):
    eh_gestor = request.user.groups.filter(name='Gestores').exists()
    tarefas = models.Tarefa.objects.all()
    projetos = Projeto.objects.all()

    if not eh_gestor:
        tarefas = tarefas.filter(responsavel=request.user)
        projetos = Projeto.objects.filter(
            tarefas__responsavel=request.user
        ).distinct()

    busca = request.GET.get('busca', '').strip()
    projeto = request.GET.get('projeto', '')
    status = request.GET.get('status', '')
    prioridade = request.GET.get('prioridade', '')
    ordem = request.GET.get('ordem', 'recentes')

    if busca:
        tarefas = tarefas.filter(titulo__icontains=busca)
    if projeto:
        tarefas = tarefas.filter(projeto_id=projeto)
    if status:
        tarefas = tarefas.filter(status=status)
    if prioridade:
        tarefas = tarefas.filter(prioridade=prioridade)
    if ordem == 'az':
        tarefas = tarefas.order_by('titulo')
    else:
        ordem = 'recentes'
        tarefas = tarefas.order_by('-criado_em')

    paginator = Paginator(tarefas, 5)
    numero = request.GET.get('page')
    page_obj = paginator.get_page(numero)

    context = {
        'page_obj': page_obj,
        'busca': busca,
        'projetos': projetos,
        'status_choices': models.Tarefa.Status.choices,
        'prioridade_choices': models.Tarefa.Prioridade.choices,
        'f_projeto': projeto,
        'f_status': status,
        'f_prioridade': prioridade,
        'ordem': ordem,
        'hoje': timezone.localdate(),
    }
    return render(request, 'tarefas/tarefa_list.html', context)


@login_required
def tarefa_detalhe_view(request, pk):
    tarefas = models.Tarefa.objects.all()
    if not request.user.groups.filter(name='Gestores').exists():
        tarefas = tarefas.filter(responsavel=request.user)

    tarefa = get_object_or_404(tarefas, pk=pk)
    return render(
        request,
        'tarefas/tarefa_detail.html',
        {'object': tarefa, 'hoje': timezone.localdate()},
    )


@login_required
def tarefa_status_view(request, pk):
    if request.method != 'POST':
        return redirect('tarefas:tarefa_lista')

    tarefa = get_object_or_404(
        models.Tarefa,
        pk=pk,
        responsavel=request.user,
    )
    status = request.POST.get('status')
    if status in (
        models.Tarefa.Status.A_FAZER,
        models.Tarefa.Status.EM_ANDAMENTO,
        models.Tarefa.Status.CONCLUIDA,
    ):
        tarefa.status = status
        tarefa.save()
        messages.success(request, 'Status da tarefa atualizado com sucesso!')

    if request.POST.get('voltar') == 'detalhe':
        return redirect('tarefas:tarefa_detalhe', pk=tarefa.pk)

    return redirect('tarefas:tarefa_lista')


@login_required
@user_passes_test(usuario_gestor)
def tarefa_nova_view(request):
    projeto = request.GET.get('projeto')
    initial = {}
    if projeto:
        initial['projeto'] = projeto

    if request.method == 'POST':
        form = forms.TarefaForm(request.POST)
        if form.is_valid():
            tarefa = form.save()
            messages.success(request, 'Tarefa criada com sucesso!')
            return redirect('projetos:projeto_detalhe', pk=tarefa.projeto_id)
    else:
        form = forms.TarefaForm(initial=initial)

    return render(
        request,
        'tarefas/tarefa_form.html',
        {'form': form, 'projeto_origem': projeto},
    )


@login_required
@user_passes_test(usuario_gestor)
def tarefa_editar_view(request, pk):
    tarefa = get_object_or_404(models.Tarefa, pk=pk)

    if request.method == 'POST':
        form = forms.TarefaForm(request.POST, instance=tarefa)
        if form.is_valid():
            tarefa = form.save()
            messages.success(request, 'Tarefa atualizada com sucesso!')
            return redirect('projetos:projeto_detalhe', pk=tarefa.projeto_id)
    else:
        form = forms.TarefaForm(instance=tarefa)

    return render(request, 'tarefas/tarefa_form.html', {'form': form})


@login_required
@user_passes_test(usuario_gestor)
def tarefa_excluir_view(request, pk):
    tarefa = get_object_or_404(models.Tarefa, pk=pk)
    projeto_id = tarefa.projeto_id

    if request.method == 'POST':
        tarefa.delete()
        messages.success(request, 'Tarefa excluída com sucesso!')
        return redirect('projetos:projeto_detalhe', pk=projeto_id)

    return render(
        request,
        'tarefas/tarefa_confirm_delete.html',
        {'object': tarefa},
    )
