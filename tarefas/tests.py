from datetime import datetime, timedelta, timezone as datetime_timezone

from django.contrib.auth import get_user_model
from django.template.defaultfilters import urlencode
from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from projetos.models import Projeto
from tarefas.models import Tarefa


class TarefaWorkflowTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_user(username='tarefa-user')
        self.client.force_login(user)
        self.projeto = Projeto.objects.create(nome='Projeto de tarefas')
        self.outro_projeto = Projeto.objects.create(nome='Outro projeto')
        self.tarefa = Tarefa.objects.create(
            projeto=self.projeto,
            titulo='Tarefa de teste',
            prioridade=Tarefa.Prioridade.MEDIA,
            status=Tarefa.Status.A_FAZER,
        )

    def test_lista_tarefas_exibe_dados_e_acoes(self):
        response = self.client.get(reverse('tarefas:tarefa_lista'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.tarefa.titulo)
        self.assertContains(response, self.projeto.nome)
        self.assertContains(response, reverse('tarefas:tarefa_editar', args=[self.tarefa.pk]))
        self.assertContains(response, reverse('tarefas:tarefa_excluir', args=[self.tarefa.pk]))

    def test_filtros_de_tarefas_por_projeto_status_e_prioridade(self):
        outra_tarefa = Tarefa.objects.create(
            projeto=self.outro_projeto,
            titulo='Tarefa de outro projeto',
            prioridade=Tarefa.Prioridade.ALTA,
            status=Tarefa.Status.CONCLUIDA,
        )
        response = self.client.get(
            reverse('tarefas:tarefa_lista'),
            {
                'projeto': self.projeto.pk,
                'status': Tarefa.Status.A_FAZER,
                'prioridade': Tarefa.Prioridade.MEDIA,
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context['object_list']), [self.tarefa])
        self.assertNotContains(response, outra_tarefa.titulo)
        self.assertEqual(response.context['f_projeto'], str(self.projeto.pk))

    def test_secao_tarefas_permanece_ativa_em_todas_as_rotas(self):
        routes = [
            reverse('tarefas:tarefa_lista'),
            reverse('tarefas:tarefa_nova'),
            reverse('tarefas:tarefa_editar', args=[self.tarefa.pk]),
            reverse('tarefas:tarefa_excluir', args=[self.tarefa.pk]),
        ]

        for route in routes:
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)
                self.assertContains(
                    response,
                    'class="navigation-link is-active" href="/tarefas/" aria-current="page"',
                )
                self.assertNotContains(
                    response,
                    'class="navigation-link is-active" href="/projetos/"',
                )

    def test_tarefas_vencidas_sao_identificadas_menos_as_concluidas(self):
        ontem = timezone.localdate() - timedelta(days=1)
        atrasada = Tarefa.objects.create(
            projeto=self.projeto,
            titulo='Tarefa atrasada',
            prazo=ontem,
            status=Tarefa.Status.EM_ANDAMENTO,
        )
        concluida = Tarefa.objects.create(
            projeto=self.projeto,
            titulo='Tarefa concluída no prazo',
            prazo=ontem,
            status=Tarefa.Status.CONCLUIDA,
        )

        list_response = self.client.get(reverse('tarefas:tarefa_lista'))
        self.assertEqual(list_response.status_code, 200)
        self.assertContains(list_response, 'Atrasada', count=1)
        self.assertContains(list_response, atrasada.titulo)
        self.assertContains(list_response, concluida.titulo)

        dashboard_response = self.client.get(reverse('core:dashboard'))
        self.assertEqual(dashboard_response.status_code, 200)
        self.assertContains(dashboard_response, 'Atrasada', count=2)

        detail_response = self.client.get(
            reverse('projetos:projeto_detalhe', args=[self.projeto.pk])
        )
        self.assertEqual(detail_response.status_code, 200)
        self.assertContains(detail_response, 'Atrasada', count=1)

    def test_cadastro_de_tarefa_vincula_projeto_e_exibe_mensagem(self):
        response = self.client.post(
            reverse('tarefas:tarefa_nova'),
            {
                'projeto': self.projeto.pk,
                'titulo': 'Nova tarefa',
                'descricao': 'Descrição',
                'responsavel': '',
                'prioridade': Tarefa.Prioridade.ALTA,
                'status': Tarefa.Status.EM_ANDAMENTO,
                'prazo': '',
            },
            follow=True,
        )

        tarefa_criada = Tarefa.objects.get(titulo='Nova tarefa')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.redirect_chain[0][0],
            reverse('projetos:projeto_detalhe', args=[self.projeto.pk]),
        )
        self.assertEqual(tarefa_criada.projeto, self.projeto)
        self.assertContains(response, 'Tarefa criada com sucesso!')

    def test_cadastro_de_tarefa_sem_campos_obrigatorios_nao_salva(self):
        response = self.client.post(
            reverse('tarefas:tarefa_nova'),
            {'projeto': '', 'titulo': ''},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('projeto', response.context['form'].errors)
        self.assertIn('titulo', response.context['form'].errors)
        self.assertEqual(Tarefa.objects.count(), 1)

    def test_selects_do_formulario_de_tarefa_em_cadastro_e_edicao(self):
        responsavel = get_user_model().objects.create_user(username='responsavel')
        tarefa_com_responsavel = Tarefa.objects.create(
            projeto=self.projeto,
            titulo='Tarefa atribuída',
            responsavel=responsavel,
        )

        create_response = self.client.get(reverse('tarefas:tarefa_nova'))
        create_form = create_response.context['form']
        self.assertEqual(create_response.status_code, 200)
        self.assertEqual(
            create_form['projeto'].field.empty_label,
            'Selecione um projeto',
        )
        self.assertEqual(
            create_form['responsavel'].field.empty_label,
            'Selecione um responsável',
        )
        self.assertEqual(create_form['responsavel'].field.help_text, 'Opcional.')
        self.assertFalse(create_form['responsavel'].field.required)
        self.assertNotIn('required-field', create_form['responsavel'].label_tag())
        self.assertIn('required-field', create_form['projeto'].label_tag())
        self.assertContains(create_response, 'Opcional.')
        self.assertIn('Selecione um projeto', str(create_form['projeto']))
        self.assertIn(self.projeto.nome, str(create_form['projeto']))
        self.assertIn('Selecione um responsável', str(create_form['responsavel']))
        self.assertIn(responsavel.username, str(create_form['responsavel']))
        self.assertEqual(create_form.instance.prioridade, Tarefa.Prioridade.MEDIA)
        self.assertEqual(create_form.instance.status, Tarefa.Status.A_FAZER)

        edit_response = self.client.get(
            reverse('tarefas:tarefa_editar', args=[tarefa_com_responsavel.pk])
        )
        edit_form = edit_response.context['form']
        self.assertEqual(edit_response.status_code, 200)
        self.assertEqual(
            edit_form['responsavel'].field.help_text,
            'Opcional.',
        )
        self.assertContains(edit_response, 'Opcional.')
        self.assertIn('Selecione um projeto', str(edit_form['projeto']))
        self.assertIn('selected', str(edit_form['projeto']))
        self.assertIn('Selecione um responsável', str(edit_form['responsavel']))
        self.assertIn('selected', str(edit_form['responsavel']))
        self.assertEqual(edit_form['projeto'].value(), self.projeto.pk)
        self.assertEqual(edit_form['responsavel'].value(), responsavel.pk)
        self.assertEqual(edit_form.instance.projeto, self.projeto)
        self.assertEqual(edit_form.instance.responsavel, responsavel)

    def test_edicao_de_tarefa_atualiza_projeto_e_exibe_mensagem(self):
        response = self.client.post(
            reverse('tarefas:tarefa_editar', args=[self.tarefa.pk]),
            {
                'projeto': self.outro_projeto.pk,
                'titulo': 'Tarefa editada',
                'descricao': 'Descrição atualizada',
                'responsavel': '',
                'prioridade': Tarefa.Prioridade.BAIXA,
                'status': Tarefa.Status.CONCLUIDA,
                'prazo': '',
            },
            follow=True,
        )

        self.tarefa.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.redirect_chain[0][0],
            reverse('projetos:projeto_detalhe', args=[self.outro_projeto.pk]),
        )
        self.assertEqual(self.tarefa.projeto, self.outro_projeto)
        self.assertEqual(self.tarefa.status, Tarefa.Status.CONCLUIDA)
        self.assertContains(response, 'Tarefa atualizada com sucesso!')

    def test_exclusao_de_tarefa_exige_post_e_exibe_mensagem(self):
        url = reverse('tarefas:tarefa_excluir', args=[self.tarefa.pk])
        confirmation = self.client.get(url)

        self.assertEqual(confirmation.status_code, 200)
        self.assertContains(confirmation, self.projeto.nome)
        self.assertTrue(Tarefa.objects.filter(pk=self.tarefa.pk).exists())

        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.redirect_chain[0][0],
            reverse('projetos:projeto_detalhe', args=[self.projeto.pk]),
        )
        self.assertFalse(Tarefa.objects.filter(pk=self.tarefa.pk).exists())
        self.assertContains(response, 'Tarefa excluída com sucesso!')

    def test_cancelar_exclusao_preserva_contexto_de_lista_e_filtros(self):
        lista_com_filtros = (
            f"{reverse('tarefas:tarefa_lista')}?status={Tarefa.Status.A_FAZER}"
            f"&projeto={self.projeto.pk}"
        )
        confirmation_url = reverse('tarefas:tarefa_excluir', args=[self.tarefa.pk])
        response = self.client.get(
            confirmation_url,
            {'next': lista_com_filtros},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['cancel_url'], lista_com_filtros)

    def test_link_de_exclusao_na_lista_transporta_os_filtros_para_cancelamento(self):
        response = self.client.get(
            reverse('tarefas:tarefa_lista'),
            {
                'status': Tarefa.Status.A_FAZER,
                'projeto': self.projeto.pk,
            },
        )
        lista_com_filtros = response.wsgi_request.get_full_path()
        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f"?next={urlencode(lista_com_filtros)}",
        )

        confirmation = self.client.get(
            reverse('tarefas:tarefa_excluir', args=[self.tarefa.pk]),
            {'next': lista_com_filtros},
        )
        self.assertEqual(
            confirmation.context['cancel_url'],
            lista_com_filtros,
        )

    def test_cancelar_exclusao_usa_referer_local_e_rejeita_destino_externo(self):
        confirmation_url = reverse('tarefas:tarefa_excluir', args=[self.tarefa.pk])
        local_origin = (
            f"{reverse('tarefas:tarefa_lista')}?status={Tarefa.Status.A_FAZER}"
        )

        local_response = self.client.get(
            confirmation_url,
            HTTP_REFERER=local_origin,
        )
        self.assertEqual(local_response.context['cancel_url'], local_origin)

        external_response = self.client.get(
            confirmation_url,
            HTTP_REFERER='https://example.com/fora/',
        )
        self.assertEqual(
            external_response.context['cancel_url'],
            reverse('projetos:projeto_detalhe', args=[self.projeto.pk]),
        )


