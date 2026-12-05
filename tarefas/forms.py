from django import forms

from core.forms import EstiloMixin
from .models import Tarefa


class TarefaForm(EstiloMixin, forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['projeto'].empty_label = 'Selecione um projeto'
        self.fields['responsavel'].empty_label = 'Selecione um responsável'
        self.fields['responsavel'].help_text = 'Opcional.'

    class Meta:
        model = Tarefa
        fields = ['projeto', 'titulo', 'descricao', 'responsavel', 'prioridade', 'status', 'prazo']
        widgets = {
            'descricao': forms.Textarea(attrs={'rows': 4}),
            'prazo': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }
