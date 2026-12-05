from django.urls import path

from . import views

app_name = 'projetos'

urlpatterns = [
    path('projetos/', views.ProjetoListView.as_view(), name='projeto_lista'),
    path('projetos/novo/', views.ProjetoCreateView.as_view(), name='projeto_novo'),
    path('projetos/<int:pk>/', views.ProjetoDetailView.as_view(), name='projeto_detalhe'),
    path('projetos/<int:pk>/editar/', views.ProjetoUpdateView.as_view(), name='projeto_editar'),
    path('projetos/<int:pk>/excluir/', views.ProjetoDeleteView.as_view(), name='projeto_excluir'),
]
