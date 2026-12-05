from django import forms

from .models import Projeto


class ProjetoForm(forms.ModelForm):
    required_css_class = 'required-field'

    class Meta:
        model = Projeto
        fields = ['nome', 'descricao', 'status', 'data_inicio', 'data_fim_prevista']
        widgets = {
            'nome': forms.TextInput(attrs={'class': 'campo'}),
            'descricao': forms.Textarea(attrs={'class': 'campo', 'rows': 4}),
            'status': forms.Select(attrs={'class': 'campo'}),
            'data_inicio': forms.DateInput(attrs={'class': 'campo', 'type': 'date'}, format='%Y-%m-%d'),
            'data_fim_prevista': forms.DateInput(attrs={'class': 'campo', 'type': 'date'}, format='%Y-%m-%d'),
        }

    def clean(self):
        dados = super().clean()
        inicio = dados.get('data_inicio')
        fim = dados.get('data_fim_prevista')
        if inicio and fim and fim < inicio:
            self.add_error('data_fim_prevista', 'O término não pode ser anterior ao início.')
        return dados
