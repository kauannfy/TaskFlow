from django.utils import timezone
from django.views.generic import TemplateView

from projetos.models import Projeto
from tarefas.models import Tarefa


class DashboardView(TemplateView):
    template_name = 'core/dashboard.html'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['total_projetos'] = Projeto.objects.count()
        ctx['total_tarefas'] = Tarefa.objects.count()
        ctx['tarefas_a_fazer'] = Tarefa.objects.filter(status=Tarefa.Status.A_FAZER).count()
        ctx['tarefas_em_andamento'] = Tarefa.objects.filter(status=Tarefa.Status.EM_ANDAMENTO).count()
        ctx['tarefas_concluidas'] = Tarefa.objects.filter(status=Tarefa.Status.CONCLUIDA).count()
        ctx['projetos_recentes'] = Projeto.objects.all()[:5]
        ctx['tarefas_recentes'] = Tarefa.objects.select_related(
            'projeto', 'responsavel'
        ).order_by('-atualizado_em')[:5]
        ctx['tarefas_em_aberto'] = Tarefa.objects.filter(
            status__in=[Tarefa.Status.A_FAZER, Tarefa.Status.EM_ANDAMENTO]
        ).select_related('projeto').order_by('-criado_em')[:5]
        ctx['hoje'] = timezone.localdate()
        return ctx