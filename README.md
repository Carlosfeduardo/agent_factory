# Agent Factory 🤖

Uma **plataforma completa de gestão de agentes de IA** que permite criar, configurar e executar agentes através de workflows dinâmicos usando LangGraph. Sistema production-ready com interface web moderna e API completa.

## ✨ Características Principais

- 🤖 **Gestão Completa de Agentes**: Configure agentes com diferentes LLMs (GPT-3.5, GPT-4, etc.)
- 📝 **Sistema de Prompts Avançado**: Templates versionados com variáveis dinâmicas e teste em tempo real
- 🔀 **Editor Visual de Workflows**: Crie fluxos complexos com interface drag-and-drop
- 🧠 **RAG Nativo**: Knowledge Stores com upload de documentos e busca vetorial (FAISS)
- ⚡ **Execução em Tempo Real**: Workflows executados com LangGraph e monitoramento completo
- 📊 **Dashboard Avançado**: Métricas, status e atividade em tempo real
- 🔌 **API RESTful Completa**: Endpoints para todas as funcionalidades
- 🐳 **Deploy Simplificado**: Docker Compose pronto para produção

## 🏗️ Arquitetura

### Stack Tecnológica
- **Backend**: Python 3.11, FastAPI, LangGraph
- **Banco**: PostgreSQL (SQLAlchemy + Alembic)
- **Cache**: Redis
- **Containerização**: Docker + Docker Compose
- **Testes**: Pytest

### Componentes Principais

1. **Models**: Definições SQLAlchemy (Agent, Prompt, Workflow, Execution, KnowledgeStore)
2. **Services**: Regras de negócio e operações CRUD
3. **API**: Endpoints RESTful para todas as entidades
4. **Agents**: Sistema de agentes baseado em LangGraph
5. **Workflows**: Execução dinâmica de workflows

## 🚀 Instalação e Execução

### Pré-requisitos
- **Docker e Docker Compose** (recomendado)
- **Python 3.11+** (para desenvolvimento local)
- **Node.js** (opcional, apenas se modificar CSS)

### 🐳 Usando Docker (Recomendado)

1. **Clone o repositório**:
```bash
git clone <repository-url>
cd agent_factory
```

2. **Configure as variáveis de ambiente**:
```bash
cp .env.example .env
# Edite o arquivo .env e adicione sua OPENAI_API_KEY
```

3. **Execute com Docker Compose**:
```bash
docker-compose up --build
```

4. **Acesse os serviços**:
- 🌐 **Interface Web**: http://localhost:3000
- 🔌 **API Backend**: http://localhost:8000
- 📚 **Documentação API**: http://localhost:8000/docs
- 🗄️ **PostgreSQL**: localhost:5432
- ⚡ **Redis**: localhost:6379

---

### 💻 Desenvolvimento Local (macOS)

#### 1. **Preparar Ambiente Python**:
```bash
# Criar ambiente virtual
python3 -m venv venv

# Ativar ambiente virtual
source venv/bin/activate

# Instalar dependências (pode demorar devido ao LangChain/LangGraph)
pip install -r requirements.txt
```

#### 2. **Configurar Banco de Dados**:
```bash
# Inicie apenas PostgreSQL e Redis
docker-compose up db redis -d

# Execute as migrations
alembic upgrade head
```

#### 3. **Configurar Variáveis de Ambiente**:
```bash
# Crie o arquivo .env
cp .env.example .env

# Configure pelo menos:
export OPENAI_API_KEY="sua_chave_openai_aqui"
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/desafio_agent"
export REDIS_URL="redis://localhost:6379"
```

#### 4. **Executar Backend**:
```bash
# Com venv ativado
python -m src.main
```

#### 5. **Executar Frontend**:
```bash
# Em outro terminal, servir arquivos estáticos
cd webapp/build
python -m http.server 3000
# Ou use qualquer servidor de arquivos estáticos
```

## 📊 Banco de Dados

### Modelos Principais

#### Agent
- Configuração de agentes de IA
- Vincula prompts e knowledge stores
- Suporte a diferentes modelos (GPT-3.5, GPT-4, etc.)

#### Prompt
- Templates de prompts versionados
- Suporte a variáveis dinâmicas

#### Workflow  
- Definição de grafos de execução
- Nós representam agentes
- Edges definem o fluxo

#### Execution
- Histórico de execuções
- Logs e resultados
- Estados: pending, running, success, error

#### KnowledgeStore
- Configuração de bases de conhecimento
- Integração para RAG

### Migrations

```bash
# Criar nova migration
alembic revision --autogenerate -m "Description"

# Aplicar migrations
alembic upgrade head

# Reverter migration
alembic downgrade -1
```

## 🖥️ Interface Web

A plataforma possui uma interface web moderna e responsiva com as seguintes páginas:

### 🏠 **Dashboard Principal** (`/`)
- **Visão Geral**: Métricas em tempo real (agentes, workflows, execuções)
- **Atividade da Plataforma**: Feed de atividades recentes
- **Status dos Componentes**: Monitoramento de API, PostgreSQL, Redis, LLM
- **Ações Rápidas**: Links diretos para criar agentes, workflows e prompts
- **Performance dos Agentes**: Tabela com status e estatísticas

### 🤖 **Gestão de Agentes** (`/agents.html`)
- **Lista de Agentes**: Visualização em grid com busca e filtros
- **Criar/Editar Agentes**: 
  - Configuração de nome, descrição e modelo LLM
  - Ajuste de temperatura
  - Associação com prompts
  - Vinculação com Knowledge Stores para RAG
- **Teste de Agentes**: Interface para testar agentes individualmente
- **Ações**: Visualizar, editar, testar e deletar agentes

### 📝 **Gerenciamento de Prompts** (`/prompts.html`)
- **Lista de Prompts**: Visualização com busca e versionamento
- **Criar/Editar Prompts**:
  - Editor de texto com suporte a variáveis `{variavel}`
  - Sistema de versionamento
  - Preview em tempo real
- **Teste de Prompts**: Interface para testar prompts com variáveis
  - Configuração de modelo e temperatura
  - Inserção de valores para variáveis
  - Resultado em tempo real via OpenAI API
- **Histórico**: Visualização de versões anteriores

### 🔀 **Editor de Workflows** (`/workflows.html`)
- **Lista de Workflows**: Visualização com busca e status
- **Editor Visual**:
  - Interface drag-and-drop para criar nós
  - Conexão visual entre nós (edges)
  - Preview do grafo JSON em tempo real
  - Validação automática da estrutura
- **Configuração de Nós**:
  - Seleção de agentes para cada nó
  - Configuração de nomes e parâmetros
- **Teste de Workflows**: Execução em tempo real com monitoramento
- **Gerenciamento**: Criar, editar, visualizar e deletar workflows

### 🧠 **Knowledge Stores** (`/knowledge-stores.html`)
- **Lista de Knowledge Stores**: Visualização com estatísticas
- **Criar/Editar Knowledge Stores**:
  - Configuração de nome e descrição
  - Definição do tipo (FAISS, ChromaDB, etc.)
  - Configurações de embeddings
- **Upload de Documentos**:
  - Interface para upload de arquivos (PDF, TXT, DOC)
  - Processamento automático e indexação
  - Visualização dos documentos indexados
- **Teste de Busca**: Interface para testar busca vetorial
- **Estatísticas**: Número de documentos, tamanho da base

### ⚡ **Histórico de Execuções** (`/executions.html`)
- **Lista de Execuções**: Visualização com filtros por status
- **Detalhes da Execução**:
  - Input e output da execução
  - Logs detalhados por nó
  - Tempo de execução
  - Status em tempo real
- **Filtros Avançados**: Por workflow, status, data
- **Monitoramento**: Acompanhamento de execuções em andamento
- **Ações**: Visualizar detalhes, cancelar execuções

### 🎨 **Características da Interface**
- **Design Responsivo**: Otimizado para desktop, tablet e mobile
- **Tema Moderno**: Interface baseada no Argon Dashboard com Tailwind CSS
- **Busca Avançada**: Em todas as páginas com filtros inteligentes
- **Feedback Visual**: Loading states, toasts e confirmações
- **Navegação Intuitiva**: Menu lateral com ícones e breadcrumbs
- **Tempo Real**: Atualizações automáticas via polling da API

---

## 🔌 API RESTful Completa

### **Agents**
```
POST   /api/v1/agents/                    # Criar agente
GET    /api/v1/agents/                    # Listar agentes  
GET    /api/v1/agents/{id}                # Obter agente
PUT    /api/v1/agents/{id}                # Atualizar agente
DELETE /api/v1/agents/{id}                # Deletar agente
POST   /api/v1/agents/{id}/knowledge-stores/{ks_id}    # Associar knowledge store
DELETE /api/v1/agents/{id}/knowledge-stores/{ks_id}    # Desassociar knowledge store
```

### **Prompts**
```
POST   /api/v1/prompts/                   # Criar prompt
GET    /api/v1/prompts/                   # Listar prompts
GET    /api/v1/prompts/{id}               # Obter prompt
PUT    /api/v1/prompts/{id}               # Atualizar prompt
DELETE /api/v1/prompts/{id}               # Deletar prompt
POST   /api/v1/prompts/test               # Testar prompt com OpenAI
```

### **Workflows**
```
POST   /api/v1/workflows/                 # Criar workflow
GET    /api/v1/workflows/                 # Listar workflows
GET    /api/v1/workflows/{id}             # Obter workflow
PUT    /api/v1/workflows/{id}             # Atualizar workflow
DELETE /api/v1/workflows/{id}             # Deletar workflow
POST   /api/v1/execute                    # Executar workflow
```

### **Executions**
```
POST   /api/v1/executions/               # Criar execução
GET    /api/v1/executions/               # Listar execuções
GET    /api/v1/executions/{id}           # Obter execução
GET    /api/v1/status/{execution_id}     # Status da execução
POST   /api/v1/cancel/{execution_id}     # Cancelar execução
```

### **Knowledge Stores**
```
POST   /api/v1/knowledge-stores/         # Criar knowledge store
GET    /api/v1/knowledge-stores/         # Listar knowledge stores
GET    /api/v1/knowledge-stores/{id}     # Obter knowledge store
PUT    /api/v1/knowledge-stores/{id}     # Atualizar knowledge store
DELETE /api/v1/knowledge-stores/{id}     # Deletar knowledge store
POST   /api/v1/knowledge-stores/{id}/documents  # Upload documento
GET    /api/v1/knowledge-stores/{id}/documents  # Listar documentos
```

## 🧪 Testes

### Executar Testes Localmente (macOS)

```bash
# 1. Ativar ambiente virtual
source venv/bin/activate

# 2. Garantir que as dependências estão instaladas
pip install -r requirements.txt

# 3. Configurar banco de teste (opcional - usa SQLite por padrão)
export DATABASE_URL="postgresql://postgres:postgres@localhost:5432/test_desafio_agent"

# 4. Executar todos os testes
python -m pytest tests/ -v

# 5. Executar com cobertura
python -m pytest tests/ --cov=src --cov-report=html --cov-report=term

# 6. Executar testes específicos
python -m pytest tests/test_agents.py -v
python -m pytest tests/test_api.py -v
```

### Executar Testes com Docker

```bash
# Executar testes no container
docker-compose exec app pytest tests/ -v

# Ou construir e testar
docker-compose run --rm app pytest tests/ -v
```

### Estrutura de Testes

- `tests/test_agents.py` - Testes dos agentes e LangGraph
- `tests/test_api.py` - Testes dos endpoints da API
- `tests/conftest.py` - Configurações e fixtures compartilhadas
- `pytest.ini` - Configurações do pytest

## 🎯 Guia de Uso Completo

### **Fluxo Básico de Uso**

#### 1. **Configurar um Prompt**
1. Acesse `/prompts.html`
2. Clique em "Criar Prompt"
3. Configure:
   - Nome: "Assistente de Análise"
   - Conteúdo: `"Você é um especialista em análise. Analise: {contexto} e responda: {pergunta}"`
   - Versão: 1
4. Teste o prompt com variáveis de exemplo
5. Salve

#### 2. **Criar uma Base de Conhecimento (opcional)**
1. Acesse `/knowledge-stores.html`
2. Clique em "Criar Knowledge Store"
3. Configure nome e tipo (FAISS)
4. Upload de documentos PDF/TXT
5. Aguarde o processamento e indexação

#### 3. **Configurar um Agente**
1. Acesse `/agents.html`
2. Clique em "Criar Agente"
3. Configure:
   - Nome: "Agente Analista"
   - Modelo: `gpt-3.5-turbo`
   - Temperatura: `0.7`
   - Selecione o prompt criado
   - Associe à base de conhecimento (se desejado)
4. Teste o agente individualmente
5. Salve

#### 4. **Desenhar um Workflow**
1. Acesse `/workflows.html`
2. Clique em "Criar Workflow"
3. Use o editor visual:
   - Adicione nós (cada nó = um agente)
   - Configure as conexões entre nós
   - Visualize o preview JSON
4. Teste o workflow
5. Salve

#### 5. **Executar e Monitorar**
1. Execute via interface ou API
2. Acompanhe em `/executions.html`
3. Visualize logs e resultados
4. Analise performance

---

### **Exemplos de API (curl)**

#### Criar Prompt
```bash
curl -X POST "http://localhost:8000/api/v1/prompts/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Assistente Analítico",
    "content": "Analise o contexto: {contexto} e responda: {pergunta}",
    "version": 1
  }'
```

#### Criar Agente com RAG
```bash
curl -X POST "http://localhost:8000/api/v1/agents/" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Agente com RAG",
    "description": "Agente que usa base de conhecimento",
    "model": "gpt-3.5-turbo", 
    "temperature": 0.7,
    "prompt_id": "PROMPT_ID_AQUI",
    "knowledge_store_ids": ["KNOWLEDGE_STORE_ID_AQUI"]
  }'
```

#### Executar Workflow
```bash
curl -X POST "http://localhost:8000/api/v1/execute" \
  -H "Content-Type: application/json" \
  -d '{
    "workflow_id": "WORKFLOW_ID_AQUI",
    "input_data": {
      "message": "Execute este workflow de análise"
    }
  }'
```

#### Testar Prompt em Tempo Real
```bash
curl -X POST "http://localhost:8000/api/v1/prompts/test" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt_id": "PROMPT_ID_AQUI",
    "model": "gpt-3.5-turbo",
    "temperature": 0.7,
    "variables": {
      "contexto": "Dados de vendas Q3",
      "pergunta": "Qual foi o crescimento?"
    },
    "message": "Analise os dados fornecidos"
  }'
```

## 🔧 Configuração

### Variáveis de Ambiente

```env
# Banco de dados
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/desafio_agent

# Redis
REDIS_URL=redis://localhost:6379

# OpenAI (opcional)
OPENAI_API_KEY=sk-...

# Aplicação
SECRET_KEY=your-secret-key-here
ENVIRONMENT=development
DEBUG=true
```

## ✅ Status do Projeto

### **Já Implementado e Funcional**
- ✅ **Integração OpenAI/LangChain**: Completa com ChatOpenAI e embeddings
- ✅ **Sistema RAG**: FAISS, ChromaDB, upload de documentos, busca vetorial  
- ✅ **Editor Visual de Workflows**: Interface completa com drag-and-drop
- ✅ **Dashboard Avançado**: Métricas em tempo real e monitoramento
- ✅ **API RESTful Completa**: Todos os endpoints funcionais
- ✅ **Interface Web Moderna**: 6 páginas especializadas responsivas
- ✅ **Execução Dinâmica**: LangGraph com logs e monitoramento
- ✅ **Testes de Prompts**: Interface para testar com OpenAI API
- ✅ **Upload de Documentos**: Processamento automático para RAG
- ✅ **Deploy com Docker**: Docker Compose pronto para produção

### **Próximas Melhorias**
- [ ] **Sistema de Autenticação**: JWT/OAuth para multi-usuários
- [ ] **Webhooks para Execuções**: Notificações automáticas 
- [ ] **Editor de Workflows Avançado**: Mais tipos de nós e condicionais
- [ ] **Monitoramento Avançado**: Métricas de performance e logs centralizados
- [ ] **Templates de Workflows**: Biblioteca de workflows pré-configurados
- [ ] **Versionamento de Agentes**: Controle de versões para agentes
- [ ] **API Rate Limiting**: Controle de uso e quotas
- [ ] **Backup Automático**: Backup de dados e configurações

---

## ⚠️ Solução para Instalação Lenta

Se a instalação do `pip install -r requirements.txt` estiver muito lenta no macOS:

### **Opção 1: Usar Cache Local**
```bash
# Usar cache local do pip
pip install -r requirements.txt --cache-dir ~/.cache/pip

# Ou usar mirror brasileiro
pip install -r requirements.txt -i https://pypi.python.org/simple/
```

### **Opção 2: Instalar em Lotes**
```bash
# Instalar dependências core primeiro
pip install fastapi uvicorn sqlalchemy alembic psycopg2-binary redis

# Depois as dependências de IA (mais lentas)
pip install langchain langchain-openai langchain-community langchain-core
pip install langgraph openai

# Por último as dependências RAG
pip install langchain-chroma chromadb sentence-transformers faiss-cpu

# Resto das dependências
pip install pydantic pydantic-settings python-dotenv httpx pytest pytest-asyncio
```

### **Opção 3: Usar Docker (Recomendado)**
```bash
# Mais rápido e confiável
docker-compose up --build
```

A lentidão é comum devido à resolução de dependências do LangChain/LangGraph que têm muitas interdependências complexas.

## 🤝 Contribuição

1. Fork o projeto
2. Crie uma branch (`git checkout -b feature/nova-feature`)
3. Commit suas mudanças (`git commit -am 'Add nova feature'`)
4. Push para a branch (`git push origin feature/nova-feature`)
5. Abra um Pull Request

## 📝 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para detalhes.

## 📧 Contato

Para dúvidas ou sugestões, entre em contato através de [12213451carlos@gmail.com](mailto:12213451carlos@gmail.com).
