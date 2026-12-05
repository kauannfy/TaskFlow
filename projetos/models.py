from django.db import models


class Projeto(models.Model):
    class Status(models.TextChoices):
        PLANEJADO = 'planejado', 'Planejado'
        EM_ANDAMENTO = 'em_andamento', 'Em andamento'
        CONCLUIDO = 'concluido', 'Concluído'

    nome = models.CharField('Nome', max_length=120)
    descricao = models.TextField('Descrição', blank=True)
    status = models.CharField('Status', max_length=20, choices=Status.choices, default=Status.PLANEJADO)
    data_inicio = models.DateField('Data de início', null=True, blank=True)
    data_fim_prevista = models.DateField('Término previsto', null=True, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-criado_em']

    def __str__(self):
        return self.nome

    def percentual_concluido(self):
        total = self.tarefas.count()
        if total == 0:
            return 0
        concluidas = self.tarefas.filter(status='concluida').count()
        return round(concluidas * 100 / total)
