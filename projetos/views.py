from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.utils import timezone
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from tarefas.models import Tarefa
from .forms import ProjetoForm
from .models import Projeto


class ProjetoListView(ListView):
    model = Projeto

    def get_queryset(self):
        qs = super().get_queryset()
        status = self.request.GET.get('status')
        if status:
            qs = qs.filter(status=status)
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx['status_choices'] = Projeto.Status.choices
        ctx['f_status'] = self.request.GET.get('status', '')
        return ctx


class ProjetoDetailView(DetailView):
    model = Projeto

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        tarefas = self.object.tarefas.select_related('responsavel')
        ctx['colunas'] = [
            (rotulo, tarefas.filter(status=valor)) for valor, rotulo in Tarefa.Status.choices
        ]
        ctx['hoje'] = timezone.localdate()
        return ctx


class ProjetoCreateView(SuccessMessageMixin, CreateView):
    model = Projeto
    form_class = ProjetoForm
    success_url = reverse_lazy('projetos:projeto_lista')
    success_message = 'Projeto criado com sucesso!'


class ProjetoUpdateView(SuccessMessageMixin, UpdateView):
    model = Projeto
    form_class = ProjetoForm
    success_url = reverse_lazy('projetos:projeto_lista')
    success_message = 'Projeto atualizado com sucesso!'


class ProjetoDeleteView(SuccessMessageMixin, DeleteView):
    model = Projeto
    success_url = reverse_lazy('projetos:projeto_lista')
    success_message = 'Projeto excluído com sucesso!'
