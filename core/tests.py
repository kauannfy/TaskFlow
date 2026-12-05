from datetime import datetime, timezone as datetime_timezone

from django.conf import settings
from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from projetos.models import Projeto
from tarefas.models import Tarefa


class DashboardTests(TestCase):
    def test_fuso_horario_e_datas_locais_sao_configurados_para_fortaleza(self):
        self.assertEqual(settings.TIME_ZONE, 'America/Fortaleza')
        self.assertEqual(timezone.get_default_timezone_name(), 'America/Fortaleza')

        instante_utc = datetime(2026, 1, 1, 2, tzinfo=datetime_timezone.utc)
        self.assertEqual(
            timezone.localdate(instante_utc).isoformat(),
            '2025-12-31',
        )

    def test_dashboard_indicadores_listas_links_e_estados_vazios(self):
        projeto = Projeto.objects.create(nome='Projeto do dashboard')
        pendente = Tarefa.objects.create(
            projeto=projeto,
            titulo='Tarefa pendente',
            status=Tarefa.Status.A_FAZER,
        )
        Tarefa.objects.create(
            projeto=projeto,
            titulo='Tarefa em andamento',
            status=Tarefa.Status.EM_ANDAMENTO,
        )
        Tarefa.objects.create(
            projeto=projeto,
            titulo='Tarefa concluída',
            status=Tarefa.Status.CONCLUIDA,
        )

        response = self.client.get(reverse('core:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_projetos'], 1)
        self.assertEqual(response.context['total_tarefas'], 3)
        self.assertEqual(response.context['tarefas_a_fazer'], 1)
        self.assertEqual(response.context['tarefas_em_andamento'], 1)
        self.assertEqual(response.context['tarefas_concluidas'], 1)
        self.assertContains(response, reverse('tarefas:tarefa_editar', args=[pendente.pk]))
        self.assertContains(response, reverse('projetos:projeto_detalhe', args=[projeto.pk]))

    def test_dashboard_exibe_estados_vazios(self):
        response = self.client.get(reverse('core:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ainda não há projetos cadastrados.')
        self.assertContains(response, 'Não há tarefas pendentes ou em andamento.')
        self.assertContains(response, 'Ainda não há atualizações de tarefas.')
