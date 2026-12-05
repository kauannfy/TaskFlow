from django import forms


class EstiloMixin:
    """Aplica a classe CSS 'campo' em todos os inputs."""
    required_css_class = 'required-field'

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for campo in self.fields.values():
            campo.widget.attrs.setdefault('class', 'campo')