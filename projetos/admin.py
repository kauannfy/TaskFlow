from django.contrib import admin

from .models import Projeto


@admin.register(Projeto)
class ProjetoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'status', 'data_inicio', 'data_fim_prevista', 'criado_em')
    list_filter = ('status',)
    search_fields = ('nome', 'descricao')
