from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from projetos.models import Projeto
from tarefas.models import Tarefa


class ProjetoWorkflowTests(TestCase):
    def setUp(self):
        gestores, _ = Group.objects.get_or_create(name='Gestores')
        user = get_user_model().objects.create_user(username='projeto-user')
        user.groups.add(gestores)
        self.client.force_login(user)
        self.projeto = Projeto.objects.create(
            nome='Projeto de teste',
            descricao='Descrição do projeto',
        )

    def test_lista_projetos_exibe_projeto_e_link_de_cadastro(self):
        response = self.client.get(reverse('projetos:projeto_lista'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.projeto.nome)
        self.assertContains(response, reverse('projetos:projeto_novo'))

    def test_busca_projetos_pelo_nome(self):
        outro_projeto = Projeto.objects.create(nome='Projeto diferente')
        response = self.client.get(
            reverse('projetos:projeto_lista'),
            {'busca': 'teste'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            list(response.context['page_obj'].object_list),
            [self.projeto],
        )
        self.assertContains(response, self.projeto.nome)
        self.assertNotContains(response, outro_projeto.nome)

        sem_resultados = self.client.get(
            reverse('projetos:projeto_lista'),
            {'busca': 'inexistente'},
        )
        self.assertContains(sem_resultados, 'Nenhum resultado encontrado')

    def test_ordem_alfabetica_e_limite_de_cinco_projetos_por_pagina(self):
        nomes = ['Zulu', 'Bravo', 'Echo', 'Alpha', 'Charlie', 'Delta']
        for nome in nomes:
            Projeto.objects.create(nome=nome)

        response = self.client.get(
            reverse('projetos:projeto_lista'),
            {'ordem': 'az'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['page_obj'].paginator.per_page, 5)
        self.assertEqual(
            [projeto.nome for projeto in response.context['page_obj']],
            ['Alpha', 'Bravo', 'Charlie', 'Delta', 'Echo'],
        )
        self.assertContains(response, 'Página 1 de 2')

    def test_link_de_paginacao_preserva_busca_status_e_ordem(self):
        for numero in range(6):
            Projeto.objects.create(
                nome=f'Pesquisa pagina {numero}',
                status=Projeto.Status.PLANEJADO,
            )

        response = self.client.get(
            reverse('projetos:projeto_lista'),
            {'busca': 'Pesquisa', 'status': 'planejado', 'ordem': 'az'},
        )

        self.assertContains(
            response,
            '?busca=Pesquisa&status=planejado&ordem=az&page=2',
        )

    def test_cadastro_de_projeto_valido_exibe_mensagem(self):
        response = self.client.post(
            reverse('projetos:projeto_novo'),
            {'nome': 'Novo projeto', 'descricao': '', 'status': Projeto.Status.PLANEJADO},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.redirect_chain[0][0], reverse('projetos:projeto_lista'))
        self.assertTrue(Projeto.objects.filter(nome='Novo projeto').exists())
        self.assertContains(response, 'Projeto criado com sucesso!')

    def test_cadastro_de_projeto_invalido_nao_salva(self):
        response = self.client.post(reverse('projetos:projeto_novo'), {'nome': ''})

        self.assertEqual(response.status_code, 200)
        self.assertIn('nome', response.context['form'].errors)
        self.assertContains(
            response,
            str(response.context['form'].errors['nome'][0]),
        )
        self.assertEqual(Projeto.objects.count(), 1)

    def test_campos_obrigatorios_de_projeto_sao_identificados_sem_marcar_opcionais(self):
        create_response = self.client.get(reverse('projetos:projeto_novo'))
        create_form = create_response.context['form']

        self.assertEqual(create_response.status_code, 200)
        self.assertIn('required-field', create_form['nome'].label_tag())
        self.assertIn('required-field', create_form['status'].label_tag())
        self.assertNotIn('required-field', create_form['descricao'].label_tag())
        self.assertNotIn('required-field', create_form['data_inicio'].label_tag())

        edit_response = self.client.get(
            reverse('projetos:projeto_editar', args=[self.projeto.pk])
        )
        self.assertEqual(edit_response.status_code, 200)
        self.assertIn(
            'required-field',
            edit_response.context['form']['nome'].label_tag(),
        )

    def test_edicao_de_projeto_atualiza_dados_e_exibe_mensagem(self):
        response = self.client.post(
            reverse('projetos:projeto_editar', args=[self.projeto.pk]),
            {
                'nome': 'Projeto atualizado',
                'descricao': 'Nova descrição',
                'status': Projeto.Status.EM_ANDAMENTO,
            },
            follow=True,
        )

        self.projeto.refresh_from_db()
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.redirect_chain[0][0], reverse('projetos:projeto_lista'))
        self.assertEqual(self.projeto.nome, 'Projeto atualizado')
        self.assertContains(response, 'Projeto atualizado com sucesso!')

    def test_detalhe_lista_tarefas_por_status_e_estado_vazio(self):
        tarefa = Tarefa.objects.create(
            projeto=self.projeto,
            titulo='Tarefa em andamento',
            status=Tarefa.Status.EM_ANDAMENTO,
        )

        response = self.client.get(reverse('projetos:projeto_detalhe', args=[self.projeto.pk]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, tarefa.titulo)
        self.assertContains(response, 'Em andamento')
        self.assertContains(response, reverse('tarefas:tarefa_editar', args=[tarefa.pk]))

        tarefa.delete()
        empty_response = self.client.get(reverse('projetos:projeto_detalhe', args=[self.projeto.pk]))
        self.assertContains(empty_response, 'Este projeto ainda não possui tarefas')

    def test_secao_projetos_permanece_ativa_em_todas_as_rotas(self):
        routes = [
            reverse('projetos:projeto_lista'),
            reverse('projetos:projeto_novo'),
            reverse('projetos:projeto_detalhe', args=[self.projeto.pk]),
            reverse('projetos:projeto_editar', args=[self.projeto.pk]),
            reverse('projetos:projeto_excluir', args=[self.projeto.pk]),
        ]

        for route in routes:
            with self.subTest(route=route):
                response = self.client.get(route)
                self.assertEqual(response.status_code, 200)
                self.assertContains(
                    response,
                    'class="navigation-link is-active" href="/projetos/" aria-current="page"',
                )
                self.assertNotContains(
                    response,
                    'class="navigation-link is-active" href="/tarefas/"',
                )

    def test_exclusao_de_projeto_exige_post_e_exibe_mensagem(self):
        url = reverse('projetos:projeto_excluir', args=[self.projeto.pk])
        confirmation = self.client.get(url)

        self.assertEqual(confirmation.status_code, 200)
        self.assertContains(confirmation, 'method="post"')
        self.assertTrue(Projeto.objects.filter(pk=self.projeto.pk).exists())

        response = self.client.post(url, follow=True)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.redirect_chain[0][0], reverse('projetos:projeto_lista'))
        self.assertFalse(Projeto.objects.filter(pk=self.projeto.pk).exists())
        self.assertContains(response, 'Projeto excluído com sucesso!')

    def test_exclusao_de_projeto_remove_tarefas_relacionadas(self):
        tarefa = Tarefa.objects.create(projeto=self.projeto, titulo='Tarefa vinculada')

        self.client.post(reverse('projetos:projeto_excluir', args=[self.projeto.pk]))

        self.assertFalse(Tarefa.objects.filter(pk=tarefa.pk).exists())

    def test_confirmacao_de_exclusao_de_projeto_pluraliza_tarefas_vinculadas(self):
        Tarefa.objects.create(projeto=self.projeto, titulo='Tarefa única')
        url = reverse('projetos:projeto_excluir', args=[self.projeto.pk])

        singular_response = self.client.get(url)
        self.assertContains(
            singular_response,
            'A tarefa vinculada também será excluída.',
        )

        Tarefa.objects.create(projeto=self.projeto, titulo='Outra tarefa')
        plural_response = self.client.get(url)
        self.assertContains(
            plural_response,
            'As 2 tarefas vinculadas também serão excluídas.',
        )
        self.assertNotContains(plural_response, 'tarefa(s)')


