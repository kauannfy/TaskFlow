from datetime import datetime, timezone as datetime_timezone

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.conf import settings
from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from projetos.models import Projeto
from tarefas.models import Tarefa


class DashboardTests(TestCase):
    def setUp(self):
        gestores, _ = Group.objects.get_or_create(name='Gestores')
        user = get_user_model().objects.create_user(username='dashboard-user')
        user.groups.add(gestores)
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
        self.assertContains(response, 'Atualizações recentes')

    def test_dashboard_exibe_estados_vazios(self):
        response = self.client.get(reverse('core:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ainda não há projetos cadastrados.')
        self.assertContains(response, 'Não há tarefas pendentes ou em andamento.')
        self.assertContains(response, 'Ainda não há atualizações de tarefas.')

    def test_usuario_comum_ve_somente_suas_tarefas_no_dashboard(self):
        usuario = get_user_model().objects.create_user(username='dashboard-comum')
        outro_usuario = get_user_model().objects.create_user(username='dashboard-outro')
        projeto_proprio = Projeto.objects.create(nome='Projeto próprio')
        projeto_alheio = Projeto.objects.create(nome='Projeto alheio')
        tarefa_propria = Tarefa.objects.create(
            projeto=projeto_proprio,
            titulo='Tarefa própria no dashboard',
            responsavel=usuario,
            status=Tarefa.Status.EM_ANDAMENTO,
        )
        tarefa_alheia = Tarefa.objects.create(
            projeto=projeto_alheio,
            titulo='Tarefa alheia no dashboard',
            responsavel=outro_usuario,
        )
        self.client.force_login(usuario)

        response = self.client.get(reverse('core:dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['total_tarefas'], 1)
        self.assertEqual(response.context['tarefas_em_andamento'], 1)
        self.assertEqual(list(response.context['tarefas_recentes']), [tarefa_propria])
        self.assertEqual(list(response.context['tarefas_em_aberto']), [tarefa_propria])
        self.assertNotIn('total_projetos', response.context)
        self.assertNotIn('projetos_recentes', response.context)
        self.assertContains(response, tarefa_propria.titulo)
        self.assertNotContains(response, tarefa_alheia.titulo)
        self.assertNotContains(response, 'Projetos recentes')
        self.assertNotContains(response, 'Atualizações recentes')


class AuthenticationWorkflowTests(TestCase):
    def test_visitante_e_redirecionado_ao_login(self):
        response = self.client.get(reverse('core:dashboard'))

        self.assertRedirects(
            response,
            f"{reverse('login')}?next={reverse('core:dashboard')}",
        )

    def test_visitante_e_redirecionado_ao_login_nas_paginas_de_projetos_e_tarefas(self):
        projeto = Projeto.objects.create(nome='Projeto para visitante')
        tarefa = Tarefa.objects.create(
            projeto=projeto,
            titulo='Tarefa para visitante',
        )
        urls = [
            reverse('projetos:projeto_lista'),
            reverse('projetos:projeto_detalhe', args=[projeto.pk]),
            reverse('projetos:projeto_novo'),
            reverse('projetos:projeto_editar', args=[projeto.pk]),
            reverse('projetos:projeto_excluir', args=[projeto.pk]),
            reverse('tarefas:tarefa_lista'),
            reverse('tarefas:tarefa_detalhe', args=[tarefa.pk]),
            reverse('tarefas:tarefa_nova'),
            reverse('tarefas:tarefa_editar', args=[tarefa.pk]),
            reverse('tarefas:tarefa_excluir', args=[tarefa.pk]),
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertRedirects(
                    response,
                    f'{reverse("login")}?next={url}',
                )

    def test_post_de_visitante_para_status_ou_exclusao_nao_altera_dados(self):
        responsavel = get_user_model().objects.create_user(
            username='visitante-responsavel',
        )
        projeto = Projeto.objects.create(nome='Projeto protegido')
        tarefa = Tarefa.objects.create(
            projeto=projeto,
            titulo='Tarefa protegida',
            responsavel=responsavel,
            status=Tarefa.Status.A_FAZER,
        )
        urls_e_dados = [
            (
                reverse('tarefas:tarefa_status', args=[tarefa.pk]),
                {'status': Tarefa.Status.CONCLUIDA},
            ),
            (reverse('tarefas:tarefa_excluir', args=[tarefa.pk]), {}),
            (reverse('projetos:projeto_excluir', args=[projeto.pk]), {}),
        ]

        for url, dados in urls_e_dados:
            with self.subTest(url=url):
                response = self.client.post(url, dados)
                self.assertRedirects(
                    response,
                    f'{reverse("login")}?next={url}',
                )
                self.assertEqual(Projeto.objects.count(), 1)
                self.assertEqual(Tarefa.objects.count(), 1)
                tarefa.refresh_from_db()
                self.assertEqual(tarefa.status, Tarefa.Status.A_FAZER)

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
        self.assertContains(response, 'Criar conta')
        self.assertNotContains(response, 'aria-label="Navegação principal"')

    def test_logout_por_post_encerra_a_sessao(self):
        user = get_user_model().objects.create_user(username='logout-user')
        self.client.force_login(user)

        response = self.client.post(reverse('logout'), follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.redirect_chain[0][0], reverse('login'))
        self.assertNotIn('_auth_user_id', self.client.session)
        self.assertContains(response, 'Criar conta')
        self.assertNotContains(response, 'aria-label="Navegação principal"')


class GestorAccessTests(TestCase):
    def setUp(self):
        gestores, _ = Group.objects.get_or_create(name='Gestores')
        self.usuario_comum = get_user_model().objects.create_user(username='usuario-comum')
        self.gestor = get_user_model().objects.create_user(username='gestor')
        self.gestor.groups.add(gestores)
        self.projeto = Projeto.objects.create(nome='Projeto de acesso')
        self.tarefa = Tarefa.objects.create(
            projeto=self.projeto,
            titulo='Tarefa de acesso',
            responsavel=self.usuario_comum,
        )
        self.urls_protegidas = [
            reverse('projetos:projeto_lista'),
            reverse('projetos:projeto_novo'),
            reverse('projetos:projeto_detalhe', args=[self.projeto.pk]),
            reverse('projetos:projeto_editar', args=[self.projeto.pk]),
            reverse('projetos:projeto_excluir', args=[self.projeto.pk]),
            reverse('tarefas:tarefa_nova'),
            reverse('tarefas:tarefa_editar', args=[self.tarefa.pk]),
            reverse('tarefas:tarefa_excluir', args=[self.tarefa.pk]),
        ]

    def test_usuario_comum_recebe_403_nas_paginas_protegidas(self):
        self.client.force_login(self.usuario_comum)

        for url in self.urls_protegidas:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 403)

    def test_usuario_comum_recebe_403_em_post_de_gestao_sem_alterar_o_banco(self):
        self.client.force_login(self.usuario_comum)
        projeto_count = Projeto.objects.count()
        tarefa_count = Tarefa.objects.count()
        urls_e_dados = [
            (
                reverse('projetos:projeto_novo'),
                {
                    'nome': 'Projeto criado por usuário comum',
                    'descricao': 'Não deve ser salvo',
                    'status': Projeto.Status.PLANEJADO,
                },
            ),
            (
                reverse('projetos:projeto_editar', args=[self.projeto.pk]),
                {
                    'nome': 'Projeto alterado por usuário comum',
                    'descricao': 'Não deve ser salvo',
                    'status': Projeto.Status.EM_ANDAMENTO,
                },
            ),
            (reverse('projetos:projeto_excluir', args=[self.projeto.pk]), {}),
            (
                reverse('tarefas:tarefa_nova'),
                {
                    'projeto': self.projeto.pk,
                    'titulo': 'Tarefa criada por usuário comum',
                    'descricao': 'Não deve ser salva',
                    'responsavel': self.usuario_comum.pk,
                    'prioridade': Tarefa.Prioridade.ALTA,
                    'status': Tarefa.Status.EM_ANDAMENTO,
                    'prazo': '',
                },
            ),
            (
                reverse('tarefas:tarefa_editar', args=[self.tarefa.pk]),
                {
                    'projeto': self.projeto.pk,
                    'titulo': 'Tarefa alterada por usuário comum',
                    'descricao': 'Não deve ser salva',
                    'responsavel': self.usuario_comum.pk,
                    'prioridade': Tarefa.Prioridade.ALTA,
                    'status': Tarefa.Status.EM_ANDAMENTO,
                    'prazo': '',
                },
            ),
            (reverse('tarefas:tarefa_excluir', args=[self.tarefa.pk]), {}),
        ]

        for url, dados in urls_e_dados:
            with self.subTest(url=url):
                response = self.client.post(url, dados)
                self.assertEqual(response.status_code, 403)

        self.assertEqual(Projeto.objects.count(), projeto_count)
        self.assertEqual(Tarefa.objects.count(), tarefa_count)
        self.projeto.refresh_from_db()
        self.tarefa.refresh_from_db()
        self.assertEqual(self.projeto.nome, 'Projeto de acesso')
        self.assertEqual(self.projeto.status, Projeto.Status.PLANEJADO)
        self.assertEqual(self.tarefa.titulo, 'Tarefa de acesso')
        self.assertEqual(self.tarefa.projeto, self.projeto)
        self.assertEqual(self.tarefa.responsavel, self.usuario_comum)
        self.assertEqual(self.tarefa.status, Tarefa.Status.A_FAZER)

    def test_gestor_acessa_paginas_protegidas(self):
        self.client.force_login(self.gestor)

        for url in self.urls_protegidas:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_usuario_comum_nao_ve_botoes_ou_links_de_gestor(self):
        self.client.force_login(self.usuario_comum)
        dashboard = self.client.get(reverse('core:dashboard'))
        tarefas = self.client.get(reverse('tarefas:tarefa_lista'))

        self.assertEqual(dashboard.status_code, 200)
        self.assertEqual(tarefas.status_code, 200)
        self.assertContains(dashboard, self.projeto.nome)
        self.assertContains(tarefas, self.projeto.nome)
        for response in (dashboard, tarefas):
            self.assertNotContains(response, reverse('projetos:projeto_lista'))
            self.assertNotContains(
                response,
                reverse('projetos:projeto_detalhe', args=[self.projeto.pk]),
            )
            self.assertNotContains(response, reverse('tarefas:tarefa_nova'))
            self.assertNotContains(
                response,
                reverse('tarefas:tarefa_editar', args=[self.tarefa.pk]),
            )
            self.assertNotContains(
                response,
                reverse('tarefas:tarefa_excluir', args=[self.tarefa.pk]),
            )
        self.assertNotContains(dashboard, 'Novo projeto')
        self.assertNotContains(dashboard, 'Ver projetos')
        self.assertNotContains(tarefas, 'Cadastrar tarefa')
        self.assertNotContains(tarefas, 'Editar tarefa')
        self.assertNotContains(tarefas, 'Excluir tarefa')
