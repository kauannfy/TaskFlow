from django.urls import path

from . import views

app_name = 'tarefas'

urlpatterns = [
    path('tarefas/', views.tarefa_lista_view, name='tarefa_lista'),
    path('tarefas/<int:pk>/', views.tarefa_detalhe_view, name='tarefa_detalhe'),
    path('tarefas/<int:pk>/status/', views.tarefa_status_view, name='tarefa_status'),
    path('tarefas/nova/', views.tarefa_nova_view, name='tarefa_nova'),
    path('tarefas/<int:pk>/editar/', views.tarefa_editar_view, name='tarefa_editar'),
    path('tarefas/<int:pk>/excluir/', views.tarefa_excluir_view, name='tarefa_excluir'),
]
