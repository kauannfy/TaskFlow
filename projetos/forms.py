from django import forms

from core.forms import EstiloMixin
from .models import Projeto


class ProjetoForm(EstiloMixin, forms.ModelForm):
    class Meta:
        model = Projeto
        fields = ['nome', 'descricao', 'status', 'data_inicio', 'data_fim_prevista']
        widgets = {
            'descricao': forms.Textarea(attrs={'rows': 4}),
            'data_inicio': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
            'data_fim_prevista': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
        }

    def clean(self):
        dados = super().clean()
        inicio = dados.get('data_inicio')
        fim = dados.get('data_fim_prevista')
        if inicio and fim and fim < inicio:
            self.add_error('data_fim_prevista', 'O término não pode ser anterior ao início.')
        return dados
