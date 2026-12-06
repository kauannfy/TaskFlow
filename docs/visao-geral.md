# TASKFLOW — SISTEMA DE GESTÃO DE PROJETOS E TAREFAS

## 1. Apresentação do sistema

O **TaskFlow** é um sistema web para gerenciamento em equipe de projetos e tarefas. Um Gestor organiza projetos, cadastra tarefas e atribui cada tarefa a um usuário responsável. Usuários comuns acompanham as tarefas atribuídas a eles e atualizam seu andamento.

A proposta é reunir, em um único ambiente, as principais informações necessárias para o gerenciamento de atividades, proporcionando uma visualização mais clara daquilo que precisa ser realizado, do que está em andamento e do que já foi concluído.

O sistema utiliza tecnologias de desenvolvimento web, tendo o Django como framework para o backend e HTML, CSS e JavaScript para a construção das interfaces. Sua estrutura permite cadastrar, consultar, editar e excluir os dados relacionados aos projetos e às tarefas.

## 2. Problema identificado

A organização de projetos e atividades pode se tornar complicada quando as informações ficam distribuídas entre diferentes documentos, anotações ou ferramentas. Essa situação pode dificultar o acompanhamento das tarefas e a visualização do progresso de um projeto.

Além disso, a falta de organização pode provocar esquecimentos, atrasos, dificuldades na divisão das atividades e pouca clareza sobre quais tarefas ainda precisam ser realizadas.

Diante desse cenário, surge a necessidade de uma ferramenta que centralize essas informações e permita acompanhar as atividades de maneira simples e organizada.

O TaskFlow busca solucionar esse problema oferecendo um ambiente digital no qual os projetos e suas respectivas tarefas possam ser cadastrados, organizados e acompanhados em um único sistema.

## 3. Justificativa

O desenvolvimento do TaskFlow justifica-se pela importância de uma boa organização para a execução de projetos e atividades em equipe. Ter acesso às informações de maneira centralizada facilita o planejamento, melhora o acompanhamento das tarefas e contribui para organizar as responsabilidades de cada integrante.

A utilização de um sistema web também proporciona maior praticidade, pois permite consultar e gerenciar as informações por meio de uma interface acessível em navegadores.

Além de atender a uma necessidade de organização, o desenvolvimento do projeto possibilita aplicar conhecimentos de programação, desenvolvimento web, modelagem de dados, integração entre frontend e backend e trabalho colaborativo utilizando ferramentas de versionamento.

## 4. Objetivos

### 4.1. Objetivo geral

Desenvolver um sistema web para gerenciamento em equipe de projetos e tarefas, permitindo cadastrar, organizar, visualizar e acompanhar atividades de maneira simples e centralizada.

### 4.2. Objetivos específicos

- Permitir o cadastro e o gerenciamento de projetos.
- Possibilitar a criação de tarefas vinculadas a projetos.
- Permitir que o Gestor atribua cada tarefa a um usuário responsável.
- Permitir que o responsável acompanhe suas tarefas e atualize o status delas.
- Possibilitar a classificação das tarefas de acordo com suas prioridades.
- Permitir a atualização e o acompanhamento do status das tarefas.
- Facilitar a visualização dos projetos e das atividades relacionadas.
- Disponibilizar ao Gestor funcionalidades para edição e exclusão de projetos e tarefas.
- Apresentar as informações por meio de interfaces organizadas e intuitivas.

## 5. Público-alvo

O TaskFlow é destinado a equipes que precisam organizar projetos e distribuir tarefas entre seus integrantes. O Gestor administra os projetos e tarefas; cada usuário comum acompanha as tarefas atribuídas a ele.

## 6. Funcionamento geral do sistema

O TaskFlow organiza projetos e tarefas relacionadas a eles. Visitantes podem criar uma conta e acessar o login. As contas novas são de usuários comuns; o Administrador usa o Django Admin para criar o grupo `Gestores` e adicionar contas a ele.

O Gestor pode cadastrar, consultar, editar e excluir projetos e tarefas. Ao cadastrar ou editar uma tarefa, escolhe obrigatoriamente um usuário responsável. O Gestor acompanha todas as tarefas no Dashboard e nas listagens.

O usuário comum consulta somente as tarefas atribuídas a ele, pode alterar o status delas para A fazer, Em andamento ou Concluída e vê no Dashboard somente informações das próprias tarefas.

As listagens permitem busca, filtros, ordenação e paginação. As tarefas ficam vinculadas aos projetos correspondentes, facilitando o acompanhamento das atividades de cada projeto.

## 7. Principais funcionalidades

### 7.1. Cadastro e gerenciamento de projetos

Permitir que o Gestor crie projetos, preencha suas informações principais, consulte os projetos cadastrados, edite dados e exclua registros.

### 7.2. Cadastro de tarefas vinculadas aos projetos

Possibilitar que o Gestor crie tarefas relacionadas a projetos existentes, organizando as atividades de acordo com o projeto ao qual pertencem.

### 7.3. Definição de responsáveis

Permitir que o Gestor selecione um usuário cadastrado como responsável por cada tarefa. O responsável visualiza essa tarefa e pode atualizar seu status, sem alterar os demais dados.

### 7.4. Definição de prioridades

Possibilitar que o Gestor classifique as tarefas conforme seu nível de prioridade, ajudando a equipe a identificar quais atividades precisam de maior atenção.

### 7.5. Acompanhamento do status das tarefas

Permitir que o Gestor acompanhe os estados das tarefas e que o responsável altere o status da própria tarefa para A fazer, Em andamento ou Concluída.

### 7.6. Visualização de projetos e atividades

Disponibilizar telas para consultar projetos e tarefas relacionadas, com busca, filtros, ordenação e paginação nas listagens.

### 7.7. Edição e exclusão de registros

Permitir que o Gestor modifique informações de projetos e tarefas já cadastrados e exclua registros quando necessário.

### 7.8. Dashboard

Apresentar um painel inicial com informações resumidas conforme o perfil: o Gestor acompanha projetos e todas as tarefas; o usuário comum acompanha somente suas tarefas.

## 8. Tecnologias utilizadas

Para o desenvolvimento do TaskFlow, serão utilizadas as seguintes tecnologias:

- **Python:** linguagem de programação utilizada no desenvolvimento do backend.
- **Django:** framework responsável pela estrutura do sistema, gerenciamento de dados e processamento das funcionalidades.
- **HTML:** utilizado para estruturar as páginas da aplicação.
- **CSS:** responsável pela aparência, organização e estilização das interfaces.
- **JavaScript:** utilizado para implementar comportamentos e interações nas páginas.
- **SQLite:** banco de dados utilizado inicialmente para armazenar as informações dos projetos e das tarefas.
- **Git e GitHub:** ferramentas utilizadas para versionamento do código, armazenamento do projeto e colaboração entre os integrantes.

## 9. Resultados esperados

O TaskFlow centraliza o gerenciamento de projetos e tarefas, tornando a organização das atividades da equipe mais simples e eficiente.

O Gestor pode cadastrar projetos, adicionar tarefas, atribuir responsáveis e definir prioridades. Cada usuário comum acompanha suas tarefas e atualiza o andamento delas por meio da aplicação.

Além disso, o projeto deverá demonstrar a aplicação prática dos conhecimentos adquiridos durante o curso Técnico Integrado em Informática, envolvendo desenvolvimento frontend e backend, integração com banco de dados, organização de código e utilização de ferramentas de versionamento.

## 10. Considerações finais

O TaskFlow oferece uma solução para equipes organizarem projetos e acompanharem suas atividades. Ao reunir informações sobre projetos, tarefas, responsáveis, prioridades e status em um único ambiente, o sistema facilita o planejamento e o acompanhamento das demandas.

O desenvolvimento da aplicação também representa uma oportunidade de aplicar conhecimentos técnicos na construção de um sistema web completo, desde o planejamento e a documentação até a implementação e os testes das funcionalidades.

Dessa maneira, o TaskFlow reúne praticidade e organização em uma ferramenta para gerenciamento em equipe de projetos e tarefas.