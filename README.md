# Sistema AEE

Sistema web desenvolvido em Django para auxiliar no gerenciamento de estudantes atendidos pelo Atendimento Educacional Especializado (AEE), permitindo o acompanhamento pedagógico, o gerenciamento de Planos Educacionais Individualizados (PEI) e a organização das informações da equipe.

## Funcionalidades

### 1. Gerenciamento de estudantes
- Cadastro de estudantes.
- Edição dos dados dos estudantes.
- Consulta e listagem de estudantes.
- Pesquisa de estudantes.
- Inativação de estudantes.
- Associação de docentes aos estudantes.

### 2. Gerenciamento de PEI
- Criação de Planos Educacionais Individualizados.
- Listagem dos PEIs cadastrados.
- Envio de PEI para análise.
- Aprovação de PEI.
- Devolução de PEI para ajustes.
- Edição de PEI.
- Criação de novas versões.
- Registro do histórico de alterações.

### 3. Acompanhamento pedagógico
- Cadastro de acompanhamentos dos estudantes.
- Registro de orientações pedagógicas.
- Identificação do responsável pelo registro.
- Consulta ao histórico de acompanhamentos.
- Restrição de acesso às informações sigilosas.

### 4. Painel da equipe
- Painel destinado à equipe do AEE.
- Exibição de estudantes ativos que possuem acompanhamentos registrados.
- Controle de acesso por grupos de usuários.

## Tecnologias utilizadas

- Python 3.10.4
- Django 5.2.20
- HTML
- CSS
- Bootstrap
- SQLite (banco de dados padrão do Django, caso não tenha sido substituído)
- Git e GitHub

## Requisitos

Antes de iniciar, é necessário ter instalado:

- Python 3.10 ou superior compatível com as dependências do projeto.
- pip.
- Git.
- Um navegador atualizado.

## Instalação

### 1. Clonar o repositório

```bash
git clone URL_DO_REPOSITORIO
```

Entre na pasta do projeto:

```bash
cd NOME_DA_PASTA
```

### 2. Criar o ambiente virtual

No Windows:

```powershell
python -m venv venv
```

### 3. Ativar o ambiente virtual

No PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 5. Aplicar as migrações

Entre na pasta que contém o arquivo `manage.py` e execute:

```bash
python manage.py migrate
```

### 6. Criar um usuário administrador

```bash
python manage.py createsuperuser
```

Informe os dados solicitados pelo Django.

### 7. Iniciar o servidor

```bash
python manage.py runserver
```

Acesse o sistema pelo navegador:

http://127.0.0.1:8000/

## Como utilizar o sistema

### Login

1. Acesse o endereço local do sistema.
2. Entre com seu usuário e senha.
3. Após a autenticação, você será direcionado à página inicial.

### Estudantes

1. Acesse a listagem de estudantes.
2. Utilize a opção de cadastro para adicionar um estudante.
3. Preencha os dados solicitados.
4. Salve o cadastro.
5. Utilize as opções disponíveis para consultar, editar ou inativar estudantes.

### Planos Educacionais Individualizados (PEI)

1. Acesse a área de PEIs.
2. Crie um novo plano.
3. Preencha as informações necessárias.
4. Utilize as opções de envio para análise, aprovação ou devolução, conforme seu perfil de acesso.
5. Quando necessário, edite o plano ou crie uma nova versão.

### Acompanhamentos

1. Acesse o estudante desejado.
2. Entre na área de acompanhamentos.
3. Registre a orientação pedagógica.
4. Salve o acompanhamento.
5. Consulte os registros posteriormente, respeitando as permissões de acesso.

### Painel da equipe

1. Acesse a opção **Painel da equipe**.
2. Consulte os estudantes ativos que possuem acompanhamentos registrados.

O acesso ao painel é restrito aos usuários autorizados.

## Grupos e permissões

O sistema utiliza grupos do Django para controlar o acesso a determinadas funcionalidades.

| Grupo | Permissão |
|---|---|
| `equipe_aee` | Acesso às funcionalidades autorizadas da equipe e ao painel |
| `coordenacao_aee` | Acesso ao painel da equipe e às funcionalidades autorizadas da coordenação |

Para configurar os grupos:

1. Acesse `/admin/`.
2. Entre com um usuário administrador.
3. Localize a seção **Groups (Grupos)**.
4. Crie os grupos `equipe_aee` e `coordenacao_aee`, caso ainda não existam.
5. Associe os usuários aos grupos correspondentes.

**Importante:** as permissões de acesso devem ser respeitadas. Não compartilhe credenciais entre usuários.

## Comandos úteis

Verificar problemas no projeto:

```bash
python manage.py check
```

Criar novas migrações:

```bash
python manage.py makemigrations
```

Aplicar migrações:

```bash
python manage.py migrate
```

Criar usuário administrador:

```bash
python manage.py createsuperuser
```

Iniciar o servidor:

```bash
python manage.py runserver
```

## Estrutura do projeto

A estrutura principal esperada é:

```text
projeto/
│
├── core/
│   ├── aee/
│   │   ├── migrations/
│   │   ├── templates/
│   │   │   └── aee/
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── forms.py
│   │   ├── models.py
│   │   ├── urls.py
│   │   └── views.py
│   │
│   ├── core/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── asgi.py
│   │   └── wsgi.py
│   │
│   └── manage.py
│
├── venv/
├── README.md
└── requirements.txt
```

## Observações

- O ambiente virtual `venv` não deve ser enviado ao repositório.
- O arquivo `requirements.txt` deve conter as dependências necessárias para executar o projeto.
- Em ambiente de produção, configure adequadamente `DEBUG`, `SECRET_KEY`, banco de dados e demais opções de segurança.
- As informações dos estudantes devem ser tratadas com confidencialidade, respeitando as permissões de acesso.

## Desenvolvedores

Projeto desenvolvido como sistema de apoio ao Atendimento Educacional Especializado (AEE).