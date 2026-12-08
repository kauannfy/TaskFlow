from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import Client, TestCase
from django.utils import timezone
from django.urls import reverse

from projetos.models import Projeto
from tarefas.models import Tarefa


class TarefaWorkflowTests(TestCase):
    def setUp(self):
        gestores, _ = Group.objects.get_or_create(name='Gestores')
        self.usuario = get_user_model().objects.create_user(username='tarefa-user')
        self.usuario.groups.add(gestores)
        self.client.force_login(self.usuario)
        self.projeto = Projeto.objects.create(nome='Projeto de tarefas')
        self.outro_projeto = Projeto.objects.create(nome='Outro projeto')
        self.tarefa = Tarefa.objects.create(
            projeto=self.projeto,
            titulo='Tarefa de teste',
            responsavel=self.usuario,
            prioridade=Tarefa.Prioridade.MEDIA,
            status=Tarefa.Status.A_FAZER,
        )

    def test_lista_tarefas_exibe_dados_e_acoes(self):
        response = self.client.get(reverse('tarefas:tarefa_lista'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.tarefa.titulo)
        self.assertContains(response, self.projeto.nome)
        self.assertContains(
            response,
            f'href="{reverse("tarefas:tarefa_detalhe", args=[self.tarefa.pk])}">Ver detalhes</a>',
        )
        self.assertContains(
            response,
            f'href="{reverse("tarefas:tarefa_editar", args=[self.tarefa.pk])}?origem=tarefas">Editar tarefa</a>',
        )
        self.assertContains(
            response,
            f'href="{reverse("tarefas:tarefa_excluir", args=[self.tarefa.pk])}?origem=tarefas">Excluir tarefa</a>',
        )
        self.assertNotContains(response, 'value="em_andamento">Em andamento</button>')
        self.assertNotContains(response, 'value="concluida">Concluída</button>')

    def test_cancelar_edicao_volta_ao_detalhe_do_projeto(self):
        response = self.client.get(
            reverse('tarefas:tarefa_editar', args=[self.tarefa.pk])
        )

        self.assertContains(
            response,
            f'href="{reverse("projetos:projeto_detalhe", args=[self.projeto.pk])}">Cancelar</a>',
        )

    def test_cancelar_edicao_com_origem_tarefas_volta_a_lista(self):
        response = self.client.get(
            f"{reverse('tarefas:tarefa_editar', args=[self.tarefa.pk])}?origem=tarefas"
        )

        self.assertContains(
            response,
            f'href="{reverse("tarefas:tarefa_lista")}">Cancelar</a>',
        )

    def test_cancelar_edicao_com_origem_detalhe_volta_ao_detalhe(self):
        response = self.client.get(
            f"{reverse('tarefas:tarefa_editar', args=[self.tarefa.pk])}?origem=detalhe"
        )

        self.assertContains(
            response,
            f'href="{reverse("tarefas:tarefa_detalhe", args=[self.tarefa.pk])}">Cancelar</a>',
        )

    def test_cancelar_nova_tarefa_com_projeto_volta_ao_detalhe(self):
        response = self.client.get(
            f"{reverse('tarefas:tarefa_nova')}?projeto={self.projeto.pk}"
        )

        self.assertContains(
            response,
            f'href="{reverse("projetos:projeto_detalhe", args=[self.projeto.pk])}">Cancelar</a>',
        )

    def test_cancelar_nova_tarefa_sem_projeto_volta_a_lista(self):
        response = self.client.get(reverse('tarefas:tarefa_nova'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'href="{reverse("tarefas:tarefa_lista")}">Cancelar</a>',
        )

    def test_cancelar_nova_tarefa_com_post_invalido_volta_ao_detalhe(self):
        response = self.client.post(
            f"{reverse('tarefas:tarefa_nova')}?projeto={self.projeto.pk}",
            {
                'projeto': self.projeto.pk,
                'titulo': '',
                'descricao': '',
                'responsavel': self.usuario.pk,
                'prioridade': Tarefa.Prioridade.MEDIA,
                'status': Tarefa.Status.A_FAZER,
                'prazo': '',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'href="{reverse("projetos:projeto_detalhe", args=[self.projeto.pk])}">Cancelar</a>',
        )

    def test_responsavel_abre_detalhe_e_ve_botoes_de_status(self):
        responsavel = get_user_model().objects.create_user(username='detalhe-responsavel')
        self.tarefa.responsavel = responsavel
        self.tarefa.save(update_fields=['responsavel'])
        self.client.force_login(responsavel)

        response = self.client.get(
            reverse('tarefas:tarefa_detalhe', args=[self.tarefa.pk]),
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.tarefa.titulo)
        self.assertContains(response, 'name="voltar" value="detalhe"')
        self.assertContains(response, 'Status da tarefa:')
        self.assertContains(response, 'name="status" value="a_fazer" disabled')
        self.assertContains(response, 'name="status" value="em_andamento"')
        self.assertContains(response, 'name="status" value="concluida"')

    def test_usuario_comum_recebe_404_no_detalhe_de_tarefa_alheia(self):
        usuario = get_user_model().objects.create_user(username='detalhe-comum')
        self.client.force_login(usuario)

        response = self.client.get(
            reverse('tarefas:tarefa_detalhe', args=[self.tarefa.pk]),
        )

        self.assertEqual(response.status_code, 404)

    def test_gestor_abre_detalhe_de_tarefa_de_outra_pessoa(self):
        responsavel = get_user_model().objects.create_user(username='detalhe-outro')
        tarefa = Tarefa.objects.create(
            projeto=self.projeto,
            titulo='Tarefa de outra pessoa',
            responsavel=responsavel,
        )

        response = self.client.get(
            reverse('tarefas:tarefa_detalhe', args=[tarefa.pk]),
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, tarefa.titulo)
        self.assertContains(
            response,
            f'href="{reverse("tarefas:tarefa_editar", args=[tarefa.pk])}?origem=detalhe">Editar tarefa</a>',
        )
        self.assertContains(
            response,
            f'href="{reverse("tarefas:tarefa_excluir", args=[tarefa.pk])}?origem=detalhe">Excluir tarefa</a>',
        )

    def test_usuario_comum_ve_somente_tarefas_e_projetos_relacionados_na_lista(self):
        usuario = get_user_model().objects.create_user(username='responsavel-comum')
        outro_usuario = get_user_model().objects.create_user(username='outro-responsavel')
        tarefa_propria = Tarefa.objects.create(
            projeto=self.projeto,
            titulo='Tarefa própria',
            responsavel=usuario,
        )
        Tarefa.objects.create(
            projeto=self.projeto,
            titulo='Outra tarefa própria',
            responsavel=usuario,
        )
        outro_projeto = Projeto.objects.create(nome='Projeto de outra pessoa')
        tarefa_alheia = Tarefa.objects.create(
            projeto=outro_projeto,
            titulo='Tarefa alheia',
            responsavel=outro_usuario,
        )
        self.client.force_login(usuario)

        response = self.client.get(reverse('tarefas:tarefa_lista'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            {tarefa.pk for tarefa in response.context['page_obj'].object_list},
            {tarefa_propria.pk, Tarefa.objects.get(titulo='Outra tarefa própria').pk},
        )
        self.assertEqual(list(response.context['projetos']), [self.projeto])
        self.assertContains(response, tarefa_propria.titulo)
        self.assertNotContains(response, tarefa_alheia.titulo)
        self.assertNotContains(response, outro_projeto.nome)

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
        self.assertEqual(
            list(response.context['page_obj'].object_list),
            [self.tarefa],
        )
        self.assertNotContains(response, outra_tarefa.titulo)
        self.assertEqual(response.context['f_projeto'], str(self.projeto.pk))

    def test_busca_tarefas_pelo_titulo(self):
        outra_tarefa = Tarefa.objects.create(
            projeto=self.projeto,
            titulo='Tarefa sem correspondência',
            responsavel=self.usuario,
        )
        response = self.client.get(
            reverse('tarefas:tarefa_lista'),
            {'busca': 'teste'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context['page_obj'].object_list),
            [self.tarefa],
        )
        self.assertNotContains(response, outra_tarefa.titulo)

        sem_resultados = self.client.get(
            reverse('tarefas:tarefa_lista'),
            {'busca': 'inexistente'},
        )
        self.assertContains(sem_resultados, 'Nenhum resultado encontrado')

    def test_ordem_alfabetica_paginacao_e_filtros_preservados(self):
        for numero in range(6):
            Tarefa.objects.create(
                projeto=self.projeto,
                titulo=f'Pagina tarefa {numero}',
                responsavel=self.usuario,
                prioridade=Tarefa.Prioridade.MEDIA,
                status=Tarefa.Status.A_FAZER,
            )

        response = self.client.get(
            reverse('tarefas:tarefa_lista'),
            {
                'busca': 'Pagina',
                'projeto': self.projeto.pk,
                'status': Tarefa.Status.A_FAZER,
                'prioridade': Tarefa.Prioridade.MEDIA,
                'ordem': 'az',
            },
        )

        page_obj = response.context['page_obj']
        self.assertEqual(response.status_code, 200)
        self.assertEqual(page_obj.paginator.per_page, 5)
        self.assertEqual(
            [tarefa.titulo for tarefa in page_obj],
            [f'Pagina tarefa {numero}' for numero in range(5)],
        )
        self.assertContains(
            response,
            f'?busca=Pagina&projeto={self.projeto.pk}&status=a_fazer&prioridade=media&ordem=az&page=2',
        )

    def test_usuario_comum_nao_encontra_tarefa_alheia_pela_busca(self):
        usuario = get_user_model().objects.create_user(username='busca-comum')
        outro_usuario = get_user_model().objects.create_user(username='busca-outro')
        tarefa_alheia = Tarefa.objects.create(
            projeto=self.outro_projeto,
            titulo='Segredo de outra pessoa',
            responsavel=outro_usuario,
        )
        self.client.force_login(usuario)

        response = self.client.get(
            reverse('tarefas:tarefa_lista'),
            {'busca': 'Segredo'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context['page_obj'].object_list)
        self.assertNotContains(response, tarefa_alheia.titulo)
        self.assertContains(response, 'Nenhum resultado encontrado')

    def test_secao_tarefas_permanece_ativa_em_todas_as_rotas(self):
        routes = [
            reverse('tarefas:tarefa_lista'),
            reverse('tarefas:tarefa_detalhe', args=[self.tarefa.pk]),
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
                'responsavel': self.usuario.pk,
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
        self.assertEqual(tarefa_criada.responsavel, self.usuario)
        self.assertContains(response, 'Tarefa criada com sucesso!')

    def test_cadastro_de_tarefa_sem_campos_obrigatorios_nao_salva(self):
        response = self.client.post(
            reverse('tarefas:tarefa_nova'),
            {'projeto': '', 'titulo': ''},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('projeto', response.context['form'].errors)
        self.assertIn('titulo', response.context['form'].errors)
        self.assertIn('responsavel', response.context['form'].errors)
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
        self.assertEqual(create_form['responsavel'].field.help_text, '')
        self.assertTrue(create_form['responsavel'].field.required)
        self.assertIn('required-field', create_form['responsavel'].label_tag())
        self.assertIn('required-field', create_form['projeto'].label_tag())
        self.assertNotContains(create_response, 'Opcional.')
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
        self.assertEqual(edit_form['responsavel'].field.help_text, '')
        self.assertTrue(edit_form['responsavel'].field.required)
        self.assertNotContains(edit_response, 'Opcional.')
        self.assertIn('Selecione um projeto', str(edit_form['projeto']))
        self.assertIn('selected', str(edit_form['projeto']))
        self.assertIn('Selecione um responsável', str(edit_form['responsavel']))
        self.assertIn('selected', str(edit_form['responsavel']))
        self.assertEqual(edit_form['projeto'].value(), self.projeto.pk)
        self.assertEqual(edit_form['responsavel'].value(), responsavel.pk)
        self.assertEqual(edit_form.instance.projeto, self.projeto)
        self.assertEqual(edit_form.instance.responsavel, responsavel)

    def test_edicao_de_tarefa_atualiza_projeto_e_exibe_mensagem(self):
        novo_responsavel = get_user_model().objects.create_user(
            username='novo-responsavel',
        )
        response = self.client.post(
            reverse('tarefas:tarefa_editar', args=[self.tarefa.pk]),
            {
                'projeto': self.outro_projeto.pk,
                'titulo': 'Tarefa editada',
                'descricao': 'Descrição atualizada',
                'responsavel': novo_responsavel.pk,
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
        self.assertEqual(self.tarefa.responsavel, novo_responsavel)
        self.assertEqual(self.tarefa.status, Tarefa.Status.CONCLUIDA)
        self.assertContains(response, 'Tarefa atualizada com sucesso!')

    def test_responsavel_pode_mudar_status_da_propria_tarefa(self):
        responsavel = get_user_model().objects.create_user(username='status-owner')
        self.tarefa.responsavel = responsavel
        self.tarefa.save(update_fields=['responsavel'])
        self.client.force_login(responsavel)

        for status in (
            Tarefa.Status.EM_ANDAMENTO,
            Tarefa.Status.CONCLUIDA,
        ):
            with self.subTest(status=status):
                response = self.client.post(
                    reverse('tarefas:tarefa_status', args=[self.tarefa.pk]),
                    {'status': status},
                    follow=True,
                )

                self.tarefa.refresh_from_db()
                self.assertEqual(response.status_code, 200)
                self.assertEqual(
                    response.redirect_chain[0][0],
                    reverse('tarefas:tarefa_lista'),
                )
                self.assertEqual(self.tarefa.status, status)
                self.assertContains(
                    response,
                    'Status da tarefa atualizado com sucesso!',
                )

    def test_status_a_fazer_redireciona_de_volta_ao_detalhe(self):
        responsavel = get_user_model().objects.create_user(username='status-detail-owner')
        self.tarefa.responsavel = responsavel
        self.tarefa.status = Tarefa.Status.CONCLUIDA
        self.tarefa.save(update_fields=['responsavel', 'status'])
        self.client.force_login(responsavel)

        response = self.client.post(
            reverse('tarefas:tarefa_status', args=[self.tarefa.pk]),
            {'status': Tarefa.Status.A_FAZER, 'voltar': 'detalhe'},
        )

        self.tarefa.refresh_from_db()
        self.assertRedirects(
            response,
            reverse('tarefas:tarefa_detalhe', args=[self.tarefa.pk]),
        )
        self.assertEqual(self.tarefa.status, Tarefa.Status.A_FAZER)

    def test_usuario_recebe_404_ao_mudar_status_de_tarefa_alheia(self):
        responsavel = get_user_model().objects.create_user(username='outro-status-owner')
        usuario_comum = get_user_model().objects.create_user(username='status-common')
        self.tarefa.responsavel = responsavel
        self.tarefa.save(update_fields=['responsavel'])
        self.client.force_login(usuario_comum)

        response = self.client.post(
            reverse('tarefas:tarefa_status', args=[self.tarefa.pk]),
            {'status': Tarefa.Status.CONCLUIDA},
        )

        self.tarefa.refresh_from_db()
        self.assertEqual(response.status_code, 404)
        self.assertEqual(self.tarefa.status, Tarefa.Status.A_FAZER)

    def test_status_nao_altera_outros_dados_enviados_no_post(self):
        responsavel = get_user_model().objects.create_user(username='status-owner-fields')
        outro_responsavel = get_user_model().objects.create_user(username='forged-owner')
        self.tarefa.responsavel = responsavel
        self.tarefa.save(update_fields=['responsavel'])
        self.client.force_login(responsavel)

        response = self.client.post(
            reverse('tarefas:tarefa_status', args=[self.tarefa.pk]),
            {
                'status': Tarefa.Status.EM_ANDAMENTO,
                'titulo': 'Título adulterado',
                'descricao': 'Descrição adulterada',
                'prazo': '2030-01-01',
                'prioridade': Tarefa.Prioridade.ALTA,
                'projeto': self.outro_projeto.pk,
                'responsavel': outro_responsavel.pk,
            },
        )

        self.tarefa.refresh_from_db()
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.tarefa.status, Tarefa.Status.EM_ANDAMENTO)
        self.assertEqual(self.tarefa.titulo, 'Tarefa de teste')
        self.assertEqual(self.tarefa.descricao, '')
        self.assertIsNone(self.tarefa.prazo)
        self.assertEqual(self.tarefa.prioridade, Tarefa.Prioridade.MEDIA)
        self.assertEqual(self.tarefa.projeto, self.projeto)
        self.assertEqual(self.tarefa.responsavel, responsavel)

    def test_get_e_status_invalido_nao_alteram_a_tarefa(self):
        url = reverse('tarefas:tarefa_status', args=[self.tarefa.pk])
        responsavel = get_user_model().objects.create_user(username='status-invalid-owner')
        self.tarefa.responsavel = responsavel
        self.tarefa.save(update_fields=['responsavel'])
        self.client.force_login(responsavel)

        get_response = self.client.get(url)
        self.assertRedirects(get_response, reverse('tarefas:tarefa_lista'))
        self.tarefa.refresh_from_db()
        self.assertEqual(self.tarefa.status, Tarefa.Status.A_FAZER)

        response = self.client.post(url, {'status': 'invalido'})

        self.assertRedirects(response, reverse('tarefas:tarefa_lista'))
        self.tarefa.refresh_from_db()
        self.assertEqual(self.tarefa.status, Tarefa.Status.A_FAZER)

    def test_status_rejeita_post_sem_csrf(self):
        responsavel = get_user_model().objects.create_user(username='status-csrf-owner')
        self.tarefa.responsavel = responsavel
        self.tarefa.save(update_fields=['responsavel'])
        client = Client(enforce_csrf_checks=True)
        client.force_login(responsavel)

        response = client.post(
            reverse('tarefas:tarefa_status', args=[self.tarefa.pk]),
            {'status': Tarefa.Status.CONCLUIDA},
        )

        self.tarefa.refresh_from_db()
        self.assertEqual(response.status_code, 403)
        self.assertEqual(self.tarefa.status, Tarefa.Status.A_FAZER)

    def test_usuario_comum_nao_acessa_admin_de_tarefas(self):
        usuario_comum = get_user_model().objects.create_user(username='admin-common')
        self.client.force_login(usuario_comum)

        response = self.client.get(reverse('admin:tarefas_tarefa_changelist'))

        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/admin/login/'))

    def test_admin_usa_formulario_com_responsavel_obrigatorio(self):
        administrador = get_user_model().objects.create_superuser(
            username='admin-authorized',
            password='senha-de-teste',
        )
        self.client.force_login(administrador)
        urls = [
            reverse('admin:tarefas_tarefa_add'),
            reverse('admin:tarefas_tarefa_change', args=[self.tarefa.pk]),
        ]

        for url in urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertTrue(
                    response.context['adminform'].form.fields['responsavel'].required
                )

    def test_exclusao_de_tarefa_exige_post_e_exibe_mensagem(self):
        url = reverse('tarefas:tarefa_excluir', args=[self.tarefa.pk])
        confirmation = self.client.get(url)

        self.assertEqual(confirmation.status_code, 200)
        self.assertContains(confirmation, self.projeto.nome)
        cancel_url = reverse('projetos:projeto_detalhe', args=[self.projeto.pk])
        self.assertContains(confirmation, f'href="{cancel_url}">Cancelar</a>')
        self.assertTrue(Tarefa.objects.filter(pk=self.tarefa.pk).exists())

        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.redirect_chain[0][0],
            reverse('projetos:projeto_detalhe', args=[self.projeto.pk]),
        )
        self.assertFalse(Tarefa.objects.filter(pk=self.tarefa.pk).exists())
        self.assertContains(response, 'Tarefa excluída com sucesso!')

    def test_cancelar_exclusao_com_origem_tarefas_volta_a_lista(self):
        response = self.client.get(
            f"{reverse('tarefas:tarefa_excluir', args=[self.tarefa.pk])}?origem=tarefas"
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'href="{reverse("tarefas:tarefa_lista")}">Cancelar</a>',
        )

    def test_cancelar_exclusao_com_origem_detalhe_volta_ao_detalhe(self):
        response = self.client.get(
            f"{reverse('tarefas:tarefa_excluir', args=[self.tarefa.pk])}?origem=detalhe"
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(
            response,
            f'href="{reverse("tarefas:tarefa_detalhe", args=[self.tarefa.pk])}">Cancelar</a>',
        )


