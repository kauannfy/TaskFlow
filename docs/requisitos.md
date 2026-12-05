# TASKFLOW — ESPECIFICAÇÃO DE REQUISITOS

## 1. Introdução

Este documento apresenta os requisitos funcionais e não funcionais do TaskFlow, uma aplicação web para gerenciamento de projetos e tarefas em equipe, com cadastro público de contas, autenticação e perfis de acesso.

O objetivo desta documentação é descrever as funcionalidades disponíveis na aplicação e as características de qualidade consideradas no seu desenvolvimento.

Os requisitos aqui definidos registram as funcionalidades do sistema e suas características de qualidade, servindo como referência para a manutenção e evolução da aplicação.

## 2. Descrição geral do sistema

O TaskFlow é uma aplicação web para organizar projetos e gerenciar as tarefas relacionadas a cada um deles em equipe. Qualquer pessoa pode criar uma conta pelo cadastro público e acessar o sistema por login. Um Gestor cria projetos e tarefas e atribui cada tarefa a um usuário responsável; cada usuário comum visualiza as tarefas atribuídas a ele e atualiza o andamento delas.

O sistema permite cadastrar, consultar, editar e excluir projetos e tarefas, definir o responsável, a prioridade e o status das atividades, e consultar as listagens com busca, filtros, ordenação e paginação.

A aplicação conta com uma interface organizada, incluindo um Dashboard com informações resumidas e páginas específicas para o gerenciamento de projetos e tarefas. Os dados exibidos variam conforme o perfil do usuário.

O sistema utiliza Python e Django no backend, HTML, CSS e JavaScript no frontend, além de um banco de dados para armazenar as informações.

### Perfis de usuário

- **Visitante:** não autenticado; acessa somente as páginas de login e de cadastro.
- **Usuário comum:** toda conta criada no cadastro público, sem grupo; visualiza somente as tarefas atribuídas a ele, altera o status delas para Em andamento ou Concluída e vê um Dashboard apenas com os próprios dados; não cria, edita nem exclui projetos ou tarefas.
- **Gestor:** usuário do grupo "Gestores"; cria, edita, exclui e consulta projetos e tarefas, atribui cada tarefa a um responsável e acompanha o andamento de todas as tarefas.
- **Administrador:** usa o Django Admin para criar o grupo "Gestores" e adicionar contas a ele.

Como toda conta nova é de usuário comum, o Administrador deve criar o grupo Gestores e adicionar ao menos uma conta a ele para que projetos e tarefas possam ser cadastrados.

## 3. Requisitos funcionais

Os requisitos funcionais descrevem as operações e funcionalidades que o sistema deverá oferecer aos usuários.

Cada requisito recebe um código de identificação iniciado por RF, seguido de um número sequencial.

### RF01 — Cadastrar projetos

O sistema deverá permitir que o Gestor cadastre novos projetos, preenchendo as informações necessárias para sua identificação e descrição.

### RF02 — Listar projetos

O sistema deverá apresentar ao Gestor a listagem dos projetos cadastrados, permitindo visualizar e consultar os projetos existentes.

### RF03 — Editar projetos

O sistema deverá permitir que o Gestor altere as informações de projetos já cadastrados, mantendo os dados atualizados.

### RF04 — Excluir projetos

O sistema deverá permitir que o Gestor exclua projetos mediante confirmação, por requisição POST. Após a confirmação, as tarefas vinculadas ao projeto serão excluídas automaticamente junto com ele.

### RF05 — Cadastrar tarefas

O sistema deverá permitir que o Gestor cadastre novas tarefas, com título, descrição, responsável (obrigatório), prioridade e status.

### RF06 — Vincular tarefas a projetos

O sistema deverá permitir associar cada tarefa a um projeto existente, possibilitando organizar as atividades de acordo com o projeto correspondente.

### RF07 — Listar tarefas

O sistema deverá apresentar as tarefas cadastradas, permitindo visualizar suas principais informações e identificar a qual projeto pertencem. O Gestor visualiza todas as tarefas; o Usuário comum visualiza somente as tarefas atribuídas a ele.

### RF08 — Editar tarefas

O sistema deverá permitir que o Gestor altere as informações de tarefas existentes, incluindo título, descrição, responsável, prioridade e demais campos disponíveis.

### RF09 — Excluir tarefas

O sistema deverá permitir que o Gestor exclua tarefas cadastradas, mediante confirmação e por requisição POST.

### RF10 — Definir responsáveis pelas tarefas

O sistema deverá exigir que o Gestor escolha, no cadastro e na edição de cada tarefa, um único usuário cadastrado como responsável por ela. O responsável visualiza a tarefa e atualiza o seu status.

### RF11 — Definir prioridades das tarefas

O sistema deverá permitir que o Gestor classifique as tarefas com as prioridades Baixa, Média e Alta, facilitando a identificação das atividades que precisam de maior atenção.

### RF12 — Atualizar o status das tarefas

O sistema deverá permitir alterar o status das tarefas entre A fazer, Em andamento e Concluída. O responsável pela tarefa (Usuário comum) pode alterar somente o status da própria tarefa, para Em andamento ou Concluída, sem modificar os demais dados; o Gestor altera o status ao editar a tarefa.

### RF13 — Visualizar tarefas relacionadas a um projeto

O sistema deverá permitir que o Gestor consulte as tarefas vinculadas a um projeto específico, facilitando o acompanhamento das atividades relacionadas a ele.

### RF14 — Exibir Dashboard

O sistema deverá disponibilizar um painel inicial. Para o Gestor, exibe o total de projetos, o total de tarefas, a quantidade de tarefas por status, os projetos recentes, as tarefas em aberto e as atualizações recentes. Para o Usuário comum, exibe somente os dados das tarefas atribuídas a ele.

### RF15 — Cadastrar conta de usuário

O sistema deverá permitir que qualquer visitante crie uma conta informando nome de usuário, nome, sobrenome, e-mail, senha e confirmação de senha. A conta é criada como Usuário comum, sem grupo e sem privilégios. O sistema recusará nome de usuário já existente e senhas diferentes, exibindo o erro, e, após o cadastro, redirecionará o usuário ao login com mensagem de sucesso.

### RF16 — Fazer login

O sistema deverá permitir que o usuário entre com nome de usuário e senha. Credenciais inválidas exibirão mensagem de erro.

### RF17 — Fazer logout

O sistema deverá permitir que o usuário autenticado encerre a sessão por requisição POST.

### RF18 — Exigir autenticação

O sistema deverá permitir o acesso sem autenticação somente às páginas de login e de cadastro e redirecionar ao login o visitante que tentar acessar qualquer outra página.

### RF19 — Restringir as funcionalidades de gestão ao Gestor

O sistema deverá negar o acesso, com erro 403, aos usuários que não pertencem ao grupo Gestores nas páginas de projetos e nas de cadastro, edição e exclusão de tarefas, mesmo que o endereço seja digitado diretamente. A verificação é feita no servidor; ocultar botões e links na interface não substitui essa verificação.

### RF20 — Buscar, filtrar e ordenar listagens

O sistema deverá permitir buscar por parte do nome do projeto ou do título da tarefa, aplicar filtros de forma cumulativa, manter a seleção nos campos de consulta e ordenar o resultado por mais recentes ou por ordem alfabética (A-Z). O Usuário comum consulta somente as próprias tarefas.

### RF21 — Paginar listagens

O sistema deverá dividir as listagens em páginas de 5 itens, exibir 'Página X de Y' e os botões Anterior e Próxima, preservando a busca e os filtros ao trocar de página.

### RF22 — Administrar o grupo Gestores

O sistema deverá permitir que o Administrador crie o grupo Gestores e adicione contas a ele pelo Django Admin, passando a tratar essas contas como Gestores.

## 4. Requisitos não funcionais

Os requisitos não funcionais estabelecem características de qualidade, desempenho, organização e funcionamento que deverão ser consideradas durante o desenvolvimento do TaskFlow.

Cada requisito recebe um código de identificação iniciado por RNF, seguido de um número sequencial.

### RNF01 — Usabilidade

O sistema deverá apresentar uma interface intuitiva e organizada, permitindo que os usuários encontrem as funcionalidades e realizem as operações disponíveis sem dificuldades desnecessárias.

### RNF02 — Organização visual

As páginas deverão manter um padrão visual consistente, utilizando elementos de interface organizados e uma disposição clara das informações.

### RNF03 — Compatibilidade

Espera-se que o sistema funcione nos principais navegadores modernos, como Google Chrome, Mozilla Firefox e Microsoft Edge, respeitando suas versões atuais e recursos compatíveis.

### RNF04 — Responsividade

Espera-se que as interfaces se adaptem adequadamente a diferentes tamanhos de tela, permitindo a utilização do sistema tanto em computadores quanto em dispositivos móveis.

### RNF05 — Desempenho

Espera-se que as páginas e operações principais apresentem tempo de resposta adequado durante a utilização normal do sistema, evitando atrasos desnecessários na consulta e no gerenciamento de projetos e tarefas.

### RNF06 — Integridade dos dados

O sistema deverá manter a consistência das informações armazenadas, garantindo que os relacionamentos entre projetos e tarefas sejam respeitados durante as operações de cadastro, edição e exclusão.

### RNF07 — Manutenibilidade

O código-fonte deverá ser organizado e estruturado de maneira que facilite a identificação, correção de erros e implementação de futuras melhorias.

### RNF08 — Validação de dados

O sistema deverá validar os dados enviados pelos formulários antes de salvá-los, verificando o preenchimento dos campos obrigatórios e a consistência das informações. Quando houver dados inválidos, deverá apresentar mensagens de erro ao usuário.

### RNF09 — Armazenamento

As informações dos projetos, tarefas e contas de usuário deverão ser armazenadas em banco de dados, permitindo sua recuperação e consulta posteriormente.

### RNF10 — Tecnologias e estrutura

O desenvolvimento deverá respeitar a arquitetura tecnológica definida para o projeto, utilizando Django no backend, HTML, CSS e JavaScript no frontend e uma estrutura organizada para os arquivos e componentes da aplicação.

### RNF11 — Segurança

O sistema deverá proteger os formulários contra CSRF, realizar exclusões somente por requisições POST com confirmação, armazenar as senhas com o hash padrão do Django e verificar a autorização no servidor a cada requisição.

### RNF12 — Interface conforme o perfil

A interface deverá exibir menu, botões e links de acordo com o perfil do usuário e informar, por mensagens claras, o resultado das ações (sucesso ou erro).

## 5. Relação entre os requisitos e as funcionalidades

A tabela a seguir apresenta uma visão resumida da relação entre os requisitos e as principais áreas do TaskFlow.

| Área do sistema | Requisitos relacionados |
|---|---|
| Gerenciamento de projetos | RF01, RF02, RF03 e RF04 |
| Gerenciamento de tarefas | RF05, RF07, RF08 e RF09 |
| Organização das atividades | RF06, RF10, RF11 e RF12 |
| Acompanhamento dos projetos | RF13 e RF14 |
| Contas e controle de acesso | RF15, RF16, RF17, RF18, RF19 e RF22 |
| Consulta de dados | RF20 e RF21 |
| Qualidade da interface | RNF01, RNF02, RNF03, RNF04 e RNF12 |
| Qualidade técnica | RNF05, RNF06, RNF07, RNF08, RNF09 e RNF10 |
| Segurança | RNF11 |

## 6. Considerações finais

A definição dos requisitos funcionais e não funcionais é uma etapa importante para orientar o desenvolvimento do TaskFlow, pois estabelece as funcionalidades esperadas e as características que deverão ser atendidas pela aplicação. Nesta versão, o sistema deixa de ser voltado a uma única pessoa e passa a contar com contas, perfis e permissões.

Os requisitos apresentados servirão como referência para a implementação do sistema e para a realização dos testes, permitindo verificar se as funcionalidades desenvolvidas correspondem ao que foi planejado.

Dessa forma, a documentação contribui para manter a organização do projeto, facilitar a comunicação entre os integrantes da equipe e garantir que o desenvolvimento siga os objetivos estabelecidos inicialmente.