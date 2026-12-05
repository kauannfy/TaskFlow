from django.contrib.auth.decorators import login_required
from django.utils import timezone
from django.shortcuts import render

from projetos.models import Projeto
from tarefas.models import Tarefa


@login_required
def dashboard_view(request):
    context = {
        'total_projetos': Projeto.objects.count(),
        'total_tarefas': Tarefa.objects.count(),
        'tarefas_a_fazer': Tarefa.objects.filter(status=Tarefa.Status.A_FAZER).count(),
        'tarefas_em_andamento': Tarefa.objects.filter(
            status=Tarefa.Status.EM_ANDAMENTO
        ).count(),
        'tarefas_concluidas': Tarefa.objects.filter(
            status=Tarefa.Status.CONCLUIDA
        ).count(),
        'projetos_recentes': Projeto.objects.all()[:5],
        'tarefas_recentes': Tarefa.objects.select_related(
            'projeto', 'responsavel'
        ).order_by('-atualizado_em')[:5],
        'tarefas_em_aberto': Tarefa.objects.filter(
            status__in=[Tarefa.Status.A_FAZER, Tarefa.Status.EM_ANDAMENTO]
        ).select_related('projeto').order_by('-criado_em')[:5],
        'hoje': timezone.localdate(),
    }
    return render(request, 'core/dashboard.html', context)
