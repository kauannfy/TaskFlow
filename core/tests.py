from datetime import datetime, timezone as datetime_timezone

from django.contrib.auth import get_user_model
from django.conf import settings
from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from projetos.models import Projeto
from tarefas.models import Tarefa


class DashboardTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='dashboard-user')
        self.client.force_login(user)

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


class AuthenticationWorkflowTests(TestCase):
    def test_visitante_e_redirecionado_ao_login(self):
        response = self.client.get(reverse('core:dashboard'))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('core:dashboard')}",
        )

    def test_login_valido_autentica_e_redireciona_ao_dashboard(self):
        user = get_user_model().objects.create_user(
            username='login-user',
            password='senha-de-teste',
        )

        response = self.client.post(
            reverse('login'),
            {'username': user.username, 'password': 'senha-de-teste'},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.redirect_chain[0][0], reverse('core:dashboard'))
        self.assertTrue(response.wsgi_request.user.is_authenticated)
        self.assertContains(response, f'Olá, {user.username}')
        self.assertContains(response, 'Sair')

    def test_login_invalido_exibe_erro(self):
        response = self.client.post(
            reverse('login'),
            {'username': 'usuario-inexistente', 'password': 'senha-incorreta'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].non_field_errors())
        self.assertContains(response, 'value="usuario-inexistente"')
        self.assertContains(response, f'href="{reverse("login")}"')
        self.assertNotContains(response, 'aria-label="Navegação principal"')

    def test_logout_por_post_encerra_a_sessao(self):
        user = get_user_model().objects.create_user(username='logout-user')
        self.client.force_login(user)

        response = self.client.post(reverse('logout'), follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.redirect_chain[0][0], reverse('login'))
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertContains(response, f'href="{reverse("login")}"')
        self.assertNotContains(response, 'aria-label="Navegação principal"')
