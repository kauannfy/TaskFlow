from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.generic import CreateView, DeleteView, ListView, UpdateView

from projetos.models import Projeto
from .forms import TarefaForm
from .models import Tarefa


class TarefaListView(ListView):
    model = Tarefa

    def get_queryset(self):
        qs = Tarefa.objects.select_related('projeto', 'responsavel')
        projeto = self.request.GET.get('projeto', '')
        status = self.request.GET.get('status', '')
        prioridade = self.request.GET.get('prioridade', '')
        if projeto.isdigit():
            qs = qs.filter(projeto_id=projeto)
        if status:
            qs = qs.filter(status=status)
        if prioridade:
            qs = qs.filter(prioridade=prioridade)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['projetos'] = Projeto.objects.all()
        ctx['status_choices'] = Tarefa.Status.choices
        ctx['prioridade_choices'] = Tarefa.Prioridade.choices
        ctx['f_projeto'] = self.request.GET.get('projeto', '')
        ctx['f_status'] = self.request.GET.get('status', '')
        ctx['f_prioridade'] = self.request.GET.get('prioridade', '')
        ctx['hoje'] = timezone.localdate()
        return ctx


class TarefaSucessoMixin:
    """Depois de salvar/excluir, volta para a página do projeto da tarefa."""

    def get_success_url(self):
        return reverse('projetos:projeto_detalhe', args=[self.object.projeto_id])


class TarefaCreateView(TarefaSucessoMixin, SuccessMessageMixin, CreateView):
    model = Tarefa
    form_class = TarefaForm
    success_message = 'Tarefa criada com sucesso!'

    def get_initial(self):
        initial = super().get_initial()
        projeto = self.request.GET.get('projeto')
        if projeto:
            initial['projeto'] = projeto
        return initial


class TarefaUpdateView(TarefaSucessoMixin, SuccessMessageMixin, UpdateView):
    model = Tarefa
    form_class = TarefaForm
    success_message = 'Tarefa atualizada com sucesso!'


class TarefaDeleteView(TarefaSucessoMixin, SuccessMessageMixin, DeleteView):
    model = Tarefa
    success_message = 'Tarefa excluída com sucesso!'

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        request = self.request
        candidatos = (
            request.GET.get('next'),
            request.META.get('HTTP_REFERER'),
        )
        ctx['cancel_url'] = next(
            (
                url for url in candidatos
                if url and url_has_allowed_host_and_scheme(
                    url,
                    allowed_hosts={request.get_host()},
                    require_https=request.is_secure(),
                )
            ),
            reverse('projetos:projeto_detalhe', args=[self.object.projeto_id]),
        )
        return ctx
