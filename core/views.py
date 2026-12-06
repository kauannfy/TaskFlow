from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.shortcuts import render

from projetos.models import Projeto
from tarefas.models import Tarefa


@login_required
def dashboard_view(request):
    eh_gestor = request.user.groups.filter(name='Gestores').exists()
    tarefas = Tarefa.objects.all()
    if not eh_gestor:
        tarefas = tarefas.filter(responsavel=request.user)

    context = {
        'total_tarefas': tarefas.count(),
        'tarefas_a_fazer': tarefas.filter(status=Tarefa.Status.A_FAZER).count(),
        'tarefas_em_andamento': tarefas.filter(
            status=Tarefa.Status.EM_ANDAMENTO
        ).count(),
        'tarefas_concluidas': tarefas.filter(
            status=Tarefa.Status.CONCLUIDA
        ).count(),
        'tarefas_recentes': tarefas.select_related(
            'projeto', 'responsavel'
        ).order_by('-atualizado_em')[:5],
        'tarefas_em_aberto': tarefas.filter(
            status__in=[Tarefa.Status.A_FAZER, Tarefa.Status.EM_ANDAMENTO]
        ).select_related('projeto').order_by('-criado_em')[:5],
        'hoje': timezone.localdate(),
    }
    if eh_gestor:
        context['total_projetos'] = Projeto.objects.count()
        context['projetos_recentes'] = Projeto.objects.all()[:5]

    return render(request, 'core/dashboard.html', context)
