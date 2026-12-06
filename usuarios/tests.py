from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse


class CadastroUsuarioTests(TestCase):
    def test_pagina_de_cadastro_exibe_campos_e_link_para_login_sem_botao_entrar(self):
        response = self.client.get(reverse('usuarios:cadastro'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="username"')
        self.assertContains(response, 'name="password1"')
        self.assertContains(response, 'name="password2"')
        self.assertContains(response, 'Já tenho uma conta')
        self.assertContains(response, f'href="{reverse("login")}"')
        self.assertNotContains(response, '>Entrar</a>')

    def test_cadastro_basico_cria_usuario_comum_e_redireciona_ao_login(self):
        response = self.client.get(reverse('usuarios:cadastro'))

        self.assertEqual(
            set(response.context['form'].fields),
            {'username', 'password1', 'password2'},
        )
        self.assertEqual(response.context['form'].fields['password1'].help_text, '')
        self.assertNotContains(response, 'pelo menos 8 caracteres')
        self.assertNotContains(response, 'senha comumente utilizada')

        response = self.client.post(
            reverse('usuarios:cadastro'),
            {
                'username': 'usuario-novo',
                'password1': 'abc',
                'password2': 'abc',
            },
            follow=True,
        )

        usuario = get_user_model().objects.get(username='usuario-novo')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.redirect_chain[0][0], reverse('login'))
        self.assertContains(response, 'Conta criada com sucesso! Faça login.')
        self.assertFalse(usuario.groups.filter(name='Gestores').exists())

    def test_cadastro_rejeita_nome_de_usuario_duplicado(self):
        get_user_model().objects.create_user(
            username='usuario-existente',
            password='abc',
        )

        response = self.client.post(
            reverse('usuarios:cadastro'),
            {
                'username': 'usuario-existente',
                'password1': 'abc',
                'password2': 'abc',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('username', response.context['form'].errors)
        self.assertEqual(
            get_user_model().objects.filter(username='usuario-existente').count(),
            1,
        )

    def test_cadastro_exige_confirmacao_igual(self):
        response = self.client.post(
            reverse('usuarios:cadastro'),
            {
                'username': 'usuario-senhas-diferentes',
                'password1': 'abc',
                'password2': 'def',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn('password2', response.context['form'].errors)
        self.assertFalse(
            get_user_model().objects.filter(
                username='usuario-senhas-diferentes',
            ).exists()
        )