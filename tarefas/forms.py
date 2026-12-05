from django import forms

from .models import Tarefa


class TarefaForm(forms.ModelForm):
    required_css_class = 'required-field'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['projeto'].empty_label = 'Selecione um projeto'
        self.fields['responsavel'].empty_label = 'Selecione um responsável'
        self.fields['responsavel'].help_text = 'Opcional.'

    class Meta:
        model = Tarefa
        fields = ['projeto', 'titulo', 'descricao', 'responsavel', 'prioridade', 'status', 'prazo']
        widgets = {
            'projeto': forms.Select(attrs={'class': 'campo'}),
            'titulo': forms.TextInput(attrs={'class': 'campo'}),
            'descricao': forms.Textarea(attrs={'class': 'campo', 'rows': 4}),
            'responsavel': forms.Select(attrs={'class': 'campo'}),
            'prioridade': forms.Select(attrs={'class': 'campo'}),
            'status': forms.Select(attrs={'class': 'campo'}),
            'prazo': forms.DateInput(
                attrs={'class': 'campo', 'type': 'date'},
                format='%Y-%m-%d',
            ),
        }
