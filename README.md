# TaskFlow

O **TaskFlow** é uma aplicação web para gerenciamento de projetos e tarefas em equipe. Gestores organizam projetos, cadastram tarefas e atribuem cada uma a um responsável. Usuários comuns acompanham as tarefas atribuídas a eles e atualizam seu andamento.

## Funcionalidades

- Cadastro de conta, login e logout.
- Cadastro, consulta, edição e exclusão de projetos e tarefas por Gestores.
- Atribuição obrigatória de um usuário responsável para cada tarefa.
- Consulta de tarefas atribuídas e atualização de status pelo usuário responsável.
- Busca, filtros, ordenação e paginação nas listagens de projetos e tarefas.
- Dashboard com dados de todos os projetos e tarefas para Gestores e dados das próprias tarefas para usuários comuns.

## Perfis

- **Visitante:** pode criar uma conta e acessar o login.
- **Usuário comum:** vê somente as tarefas atribuídas a ele e pode marcá-las como A fazer, Em andamento ou Concluída.
- **Gestor:** usuário do grupo `Gestores`; gerencia projetos e tarefas e acompanha todas as tarefas.

## Apps

- **core:** Dashboard.
- **projetos:** model, formulário, views, rotas, administração, templates e testes de projetos.
- **tarefas:** model, formulário, views, rotas, administração, templates e testes de tarefas.
- **usuarios:** cadastro de contas e controle do perfil Gestor.

## Tecnologias

- Python e Django 5.2
- HTML, CSS e JavaScript
- SQLite

## Como instalar e executar

Requisitos: Python 3.10 ou superior e Git.

Clone o repositório e entre na pasta do projeto:

```bash
git clone https://github.com/kauannfy/TaskFlow.git
cd TaskFlow
```

Crie e ative um ambiente virtual:

```bash
python -m venv venv
```

No Windows:

```powershell
venv\Scripts\activate
```

No macOS ou Linux:

```bash
source venv/bin/activate
```

Instale as dependências, prepare o banco de dados e crie uma conta administrativa:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
```

Inicie o servidor:

```bash
python manage.py runserver
```

A aplicação fica em <http://127.0.0.1:8000/> e a administração do Django em <http://127.0.0.1:8000/admin/>.

## Criar o grupo Gestores

1. Acesse `/admin/` com a conta administrativa.
2. Em **Groups/Grupos**, crie um grupo com o nome `Gestores`.
3. Crie uma conta pelo cadastro público em `/usuarios/cadastro/` ou use uma conta existente.
4. Em **Users/Usuários**, edite essa conta, selecione o grupo `Gestores` e salve.

Contas criadas pelo cadastro público não entram automaticamente no grupo e começam como usuários comuns.

## Testes

Com o ambiente virtual ativado, execute:

```bash
python manage.py test
```
