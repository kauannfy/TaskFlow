from django.urls import path

from . import views

app_name = 'projetos'

urlpatterns = [
    path('projetos/', views.listar_projetos, name='projeto_lista'),
    path('projetos/novo/', views.cadastrar_projeto, name='projeto_novo'),
    path('projetos/<int:pk>/', views.detalhar_projeto, name='projeto_detalhe'),
    path('projetos/<int:pk>/editar/', views.editar_projeto, name='projeto_editar'),
    path('projetos/<int:pk>/excluir/', views.excluir_projeto, name='projeto_excluir'),
]