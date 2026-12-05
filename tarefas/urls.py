from django.urls import path

from . import views

app_name = 'tarefas'

urlpatterns = [
    path('tarefas/', views.TarefaListView.as_view(), name='tarefa_lista'),
    path('tarefas/nova/', views.TarefaCreateView.as_view(), name='tarefa_nova'),
    path('tarefas/<int:pk>/editar/', views.TarefaUpdateView.as_view(), name='tarefa_editar'),
    path('tarefas/<int:pk>/excluir/', views.TarefaDeleteView.as_view(), name='tarefa_excluir'),
]
