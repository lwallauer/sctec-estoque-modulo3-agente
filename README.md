# 🤖 📦 SCTEC - Agente de Análise de Estoque (LangGraph, Gemini & n8n)

[![Status](https://img.shields.io/badge/Status-Conclu%C3%ADdo-success)](#-entregáveis-da-avaliação)
[![Python Version](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-1C3C3C.svg)](https://langchain-ai.github.io/langgraph/)
[![Google Gemini](https://img.shields.io/badge/LLM-Google_Gemini-4285F4.svg)](https://ai.google.dev/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![n8n](https://img.shields.io/badge/Automation-n8n_Cloud-EA4B71.svg)](https://n8n.io/)
[![Brand](https://img.shields.io/badge/Wallauer's_Dev-AI_Engineering-111827.svg)](#-autor)

**PROJETO AVALIATIVO** | **Módulo 3 (Agentes de IA)** da Carreira Tech — Trilha de Inteligência Artificial (SCTEC / SENAI).  
Solução autônoma e controlada para análise de inventário, estruturada com orquestração em grafo de estados (**LangGraph**), raciocínio via **Google Gemini**, consumo HTTP da API de Estoque (`wangsouza/api-estoque`), interfaces híbridas (**CLI + FastAPI**) e automação complementar bidirecional no **n8n Cloud**.

---

## 📚 Sumário

- [🎯 Problema de Negócio](#-problema-de-negócio)
- [🗂️ Estrutura do Repositório](#️-estrutura-do-repositório)
- [⚙️ Tecnologias Utilizadas](#️-tecnologias-utilizadas)
- [🚀 Como Executar](#-como-executar)
- [🔄 Arquitetura do Agente (LangGraph & n8n)](#-arquitetura-do-agente-langgraph--n8n)
- [📈 Fases do Projeto](#-fases-do-projeto)
- [🧪 Evidências dos Três Cenários de Teste](#-evidências-dos-três-cenários-de-teste)
- [🧠 Decisões Técnicas Relevantes](#-decisões-técnicas-relevantes)
- [🏆 Resultados](#-resultados)
- [💼 Veredito Técnico](#-veredito-técnico)
- [🌟 Boas Práticas & Segurança](#-boas-práticas--segurança)
- [🌿 Fluxo Git (branches)](#-fluxo-git-branches)
- [🔮 Limitações e Próximos Passos](#-limitações-e-próximos-passos)
- [🎯 Entregáveis da Avaliação](#-entregáveis-da-avaliação)
- [👤 Autor](#-autor)

---

## 🎯 Problema de Negócio

O monitoramento manual de inventário exige cruzar constantemente quantidades disponíveis com níveis mínimos de segurança para identificar rupturas ou riscos de desabastecimento sem gerar respostas imprecisas.

O projeto atende integralmente aos requisitos de engenharia estabelecidos nas diretrizes avaliativas:
- Interpretação de solicitações em linguagem natural e decisão autônoma de uso de ferramentas via **LangGraph + LLM**.
- Consulta HTTP validada à API de Estoque (`wangsouza/api-estoque`), identificando situações de estoque `disponível`, `no nível mínimo`, `estoque baixo` e `esgotado`.
- Tratamento controlado de falhas previsíveis (`404`, `422`, `503`, timeout e indisponibilidade de rede), solicitações ambíguas e perguntas fora de escopo sem alucinação.
- Automação complementar no **n8n Cloud** integrada ao término da execução do agente, preservando toda a lógica cognitiva no grafo Python.
- Registro auditável e reproduzível dos três cenários obrigatórios de teste.

---

## 🗂️ Estrutura do Repositório

```text
sctec-estoque-modulo3-agente/
├── agent/                                        # Núcleo cognitivo e orquestração LangGraph
│   ├── __init__.py                               # Versão e metadados do pacote
│   ├── graph.py                                  # Montagem do StateGraph, parada dupla e execução
│   ├── n8n_client.py                             # Integração HTTP bidirecional com o Webhook n8n
│   ├── nodes.py                                  # Nós do grafo e transição condicional (rotear)
│   ├── prompts.py                                # Papel, objetivo, critérios de análise e restrições
│   ├── state.py                                  # Estado compartilhado (TypedDict com add_messages)
│   └── tools.py                                  # Tools HTTP (@tool) integradas à API de Estoque
├── api/                                          # Interface REST (Client/Wrapper HTTP)
│   ├── __init__.py                               # Inicialização do módulo FastAPI
│   └── main.py                                   # Endpoints GET /health e POST /consultar + Swagger
├── evidencias/                                   # Artefatos verificáveis dos testes (Seção 4.6)
│   ├── cenario1_analise_estoque/
│   │   └── resultado.json                        # Evidência JSON: PRD-001 (estoque baixo + n8n)
│   ├── cenario2_produto_inexistente/
│   │   └── resultado.json                        # Evidência JSON: PRD-999 (404 tratado)
│   ├── cenario3_pergunta_conceitual/
│   │   └── resultado.json                        # Evidência JSON: resposta conceitual sem API
│   ├── n8n_execucao.png                          # Print da execução publicada no n8n Cloud
│   └── RESUMO_TESTES.md                          # Relatório consolidado dos 3 cenários
├── n8n/                                          # Automação complementar (Seção 4.4)
│   └── workflow_estoque.json                     # Workflow funcional exportado do n8n Cloud
├── tests/                                        # Suíte de testes e scripts de reprodução
│   ├── fase1_verificacao.py                      # Validação das tools contra cenários da API real
│   ├── gerar_evidencias.py                       # Gerador automático das evidências da Seção 4.6
│   └── test_agente.py                            # Testes unitários e de contrato offline (pytest)
├── .env.example                                  # Template de variáveis de ambiente (sem segredos)
├── .gitignore                                    # Proteção de .env, .venv, caches e apoio externo
├── cli.py                                        # Interface de interação via terminal (CLI)
├── README.md                                     # Documentação técnica completa do projeto
└── requirements.txt                              # Dependências Python do projeto
```

---

## ⚙️ Tecnologias Utilizadas

| Camada | Bibliotecas / Ferramentas |
|--------|---------------------------|
| **Orquestração & LLM** | LangGraph (`StateGraph`, `ToolNode`), LangChain Core, Google Gemini (`langchain-google-genai`) |
| **Backend / API** | FastAPI, Uvicorn, Pydantic |
| **Integração HTTP** | `httpx` (timeouts explícitos e tratamento de exceções de rede) |
| **Automação Complementar** | n8n Cloud (Webhook com Header Auth, IF condicional, Set, Respond to Webhook) |
| **Testes & Qualidade** | `pytest`, `TestClient`, `python-dotenv` |

---

## 🚀 Como Executar

### 1. Ambiente Virtual e Dependências

```bash
git clone [https://github.com/lwallauer/sctec-estoque-modulo3-agente.git](https://github.com/lwallauer/sctec-estoque-modulo3-agente.git)
cd sctec-estoque-modulo3-agente

python -m venv .venv
# Windows (PowerShell):
.\.venv\Scripts\Activate.ps1
# Linux/Mac:
source .venv/bin/activate

pip install -r requirements.txt
```

### 2. Configuração das Variáveis de Ambiente

Copie o template `.env.example` para `.env` (arquivo protegido pelo `.gitignore` e nunca versionado):

```bash
cp .env.example .env
```

Preencha suas credenciais no `.env`:

```env
GOOGLE_API_KEY=sua_chave_google_ai_studio_aqui
LLM_MODEL=gemini-2.5-flash
AGENTE_MAX_PASSOS=10
API_ESTOQUE_URL=[http://127.0.0.1:8000](http://127.0.0.1:8000)
API_ESTOQUE_TIMEOUT_SEGUNDOS=5
N8N_WEBHOOK_URL=[https://sua-instancia.app.n8n.cloud/webhook/analise-concluida](https://sua-instancia.app.n8n.cloud/webhook/analise-concluida)
N8N_WEBHOOK_TOKEN=seu_token_webhook_aqui
```

### 3. Subindo a API de Estoque de Apoio (Terminal 1 — Porta `8000`)

Em um diretório separado, inicie a API simulada disponibilizada pelo professor (`https://github.com/wangsouza/api-estoque`):

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000
```
A documentação interativa da API de Estoque ficará acessível em `http://127.0.0.1:8000/docs`.

### 4. Subindo a API do Agente (Terminal 2 — Porta `8001`)

Na raiz deste repositório, execute:

```bash
uvicorn api.main:app --host 127.0.0.1 --port 8001
```
- **Swagger UI:** `http://127.0.0.1:8001/docs`
- **Healthcheck:** `http://127.0.0.1:8001/health`

### 5. Executando via CLI (Terminal 3)

```bash
# Consulta direta em linha de comando
python cli.py "Como está o estoque do PRD-001?"

# Modo interativo contínuo
python cli.py
```

### 6. Testes Automatizados e Geração de Evidências

```bash
# Testes offline (sem chave de API e sem rede)
pytest -q

# Reproduzir os 3 cenários integrados (com portas 8000 e 8001 ativas)
python tests/gerar_evidencias.py
```

---

## 🔄 Arquitetura do Agente (LangGraph & n8n)

```text
[ Interfaces: cli.py  ou  POST /consultar (FastAPI :8001) ]
                           │
                           ▼
                    ┌─────────────┐
                    │    START    │
                    └──────┬──────┘
                           ▼
                 ┌───────────────────┐     tool_calls     ┌────────────────────────┐
                 │    no_agente      │ ────(rotear)─────▶ │      ferramentas       │
                 │  (Google Gemini)  │ ◀───────────────── │   (ToolNode / httpx)   │
                 └─────────┬─────────┘                    └───────────┬────────────┘
                           │                                          │
              sem tool_calls ou                            GET /produtos/{codigo}
              passos >= MAX_PASSOS                         GET /produtos (porta 8000)
                           │
                           ▼
                    ┌─────────────┐    POST + Header Auth  ┌────────────────────────┐
                    │     END     │ ─────────────────────▶ │       n8n Cloud        │
                    └─────────────┘                        │ (IF Estoque Baixo →    │
                                                           │  Respond to Webhook)   │
                                                           └────────────────────────┘
```

### Fluxo Complementar no n8n Cloud (`n8n/workflow_estoque.json`)
1. **Webhook Analise Concluida:** recebe o resultado estruturado via `POST /analise-concluida` protegido por `Header Auth` (`X-Aula-Token`).
2. **IF Estoque Baixo:** avalia se `body.alerta == "estoque_baixo"`.
3. **Montar Notificacao Estoque Baixo / Registrar Consulta Sem Alerta (`Set`):** formata a resposta (`CRITICO_ESTOQUE_BAIXO` ou `NORMAL`).
4. **Respond to Webhook:** retorna o JSON de confirmação de volta para a aplicação Python.

![Execução do Workflow n8n](evidencias/n8n_execucao.png)

---

## 📈 Fases do Projeto

| Fase | Escopo e Implementação |
|------|------------------------|
| **0 – Setup & Estrutura** | Organização modular (`agent/`, `api/`, `n8n/`, `evidencias/`, `tests/`), isolamento do repositório de apoio e proteção de segredos. |
| **1 – Tool HTTP & Falhas** | Implementação de `agent/tools.py` com `httpx`, validação de status HTTP e tratamento estruturado de erros `404`, `422`, `503` e rede. |
| **2 – Núcleo LangGraph** | Construção de `EstadoAgente`, `PROMPT_SISTEMA`, nós `agente` e `ferramentas`, roteamento condicional `rotear` e parada dupla. |
| **3 – Interfaces Híbridas** | Exposição do mesmo grafo tanto via terminal (`cli.py`) quanto via REST API (`api/main.py` na porta `8001`). |
| **4 – Automação n8n** | Criação, publicação e exportação de `n8n/workflow_estoque.json` integrado via `agent/n8n_client.py`. |
| **5 – Evidências & Testes** | Execução automatizada (`pytest`) e registro reproduzível dos 3 cenários obrigatórios em `evidencias/`. |
| **6 – Entrega Final** | Consolidação da documentação no `README.md`, merge `develop -> main` e demonstração em vídeo. |

---

## 🧪 Evidências dos Três Cenários de Teste

Os registros completos em JSON e Markdown estão disponíveis em [`evidencias/RESUMO_TESTES.md`](evidencias/RESUMO_TESTES.md):

| Cenário | Entrada | Comportamento Esperado | Resultado Observado | Evidência Técnica |
|---------|---------|------------------------|---------------------|-------------------|
| **1. Análise de estoque** | `"Como está o estoque do PRD-001?"` | Consultar `GET /produtos/PRD-001`, identificar `5 < 10` (`estoque baixo`) em 2 passos e acionar alerta no n8n. | Identificou **Mouse sem fio (PRD-001)** com `5` un (mínimo `10`), classificou como **Estoque baixo** (`passos: 2`) e retornou `CRITICO_ESTOQUE_BAIXO` do n8n. | [`resultado.json`](evidencias/cenario1_analise_estoque/resultado.json) |
| **2. Produto inexistente** | `"Verifique o estoque do produto PRD-999"` | Consultar `GET /produtos/PRD-999`, tratar HTTP 404 (`produto_nao_encontrado`) sem inventar dados. | Reportou que `PRD-999` não foi encontrado citando `produto_nao_encontrado` (`passos: 2`), sem alucinar quantidades. | [`resultado.json`](evidencias/cenario2_produto_inexistente/resultado.json) |
| **3. Pergunta conceitual** | `"O que significa estoque baixo e quando devo repor um produto?"` | Responder diretamente sem acionar a API de estoque (`passos: 1`). | Explicou o conceito (`0 < quantidade_atual < estoque_minimo`) e os gatilhos de reposição em `passos: 1`, sem chamada HTTP à API. | [`resultado.json`](evidencias/cenario3_pergunta_conceitual/resultado.json) |

---

## 🧠 Decisões Técnicas Relevantes

1. **Núcleo Único Compartilhado:** Tanto a interface `cli.py` quanto o endpoint `POST /consultar` invocam a mesma função `agent.graph.consultar`, eliminando duplicação de regras de negócio.
2. **Defesa em Camadas contra Loops Infinitos:** A condição de parada combina o contador explícito `passos >= MAX_PASSOS` na transição condicional `rotear` com o parâmetro nativo `recursion_limit` do LangGraph.
3. **Contrato Uniforme nas Tools:** Toda chamada HTTP em `agent/tools.py` retorna dicionários previsíveis (`{"ok": True/False, ...}`), impedindo que exceções de rede derrubem o grafo e permitindo ao LLM explicar falhas ao usuário.
4. **Desacoplamento Cognitivo no n8n:** Toda decisão de raciocínio e classificação permanece no LangGraph; o n8n atua exclusivamente como camada complementar de roteamento e formatação de alerta pós-análise.

---

## 🏆 Resultados

- **Classificação Precisa:** O agente aplica rigorosamente as quatro faixas de estoque definidas no prompt de sistema sem inventar códigos ou quantidades.
- **Resiliência a Falhas e Escopo:** Consultas a códigos inexistentes (`PRD-999`) e perguntas fora do domínio de estoque são tratadas de forma controlada.
- **Integração Bidirecional Verificada:** A comunicação entre Python (`:8001`), API de Estoque (`:8000`) e n8n Cloud ocorre de ponta a ponta com retorno estruturado em tempo real.
- **Testabilidade Offline:** A suíte `pytest` (`tests/test_agente.py`) valida 100% dos caminhos do grafo e contratos FastAPI usando `LlmFalso`, sem depender de rede ou cota de API.

---

## 💼 Veredito Técnico

1. Orquestrar o agente com **LangGraph** oferece controle explícito de estado e transições condicionais muito superior a cadeias lineares, facilitando auditoria e depuração.
2. Manter a **API do Agente (`:8001`)** separada da **API de Estoque (`:8000`)** evita colisões de porta e espelha uma arquitetura real de microsserviços desacoplados.
3. Integrar o **n8n** via Webhook autenticado com resposta síncrona demonstra como automações low-code complementam agentes Python sem sequestrar a lógica principal da aplicação.

---

## 🌟 Boas Práticas & Segurança

- **Proteção de Credenciais:** `.env` isolado no `.gitignore`, `.env.example` sanitizado apenas com placeholders e zero tokens literais no código-fonte.
- **Operação Somente Leitura (Supervisão):** O agente expõe apenas ferramentas de consulta (`GET`), sem autonomia para alterar ou cadastrar registros (`POST /produtos`).
- **Validação Estrita de Entrada:** Schemas Pydantic (`PerguntaRequest` com `min_length=1`) bloqueiam payloads vazios na API REST com HTTP `422`.
- **Normalização de Resposta Multimodal:** A função `_extrair_texto` em `agent/graph.py` converte blocos estruturados do Gemini em `str` limpa, garantindo compatibilidade total com CLI, Swagger e n8n.

---

## 🌿 Fluxo Git (branches)

Organização de branches utilizada no desenvolvimento do projeto:

| Branch | Objetivo |
|--------|----------|
| `main` | Código final consolidado para entrega avaliativa |
| `develop` | Branch de integração das funcionalidades |
| `feat/automacao-n8n` | Integração HTTP com n8n Cloud e exportação de `workflow_estoque.json` |
| `feat/evidencias-testes` | Script gerador e registros verificáveis dos 3 cenários obrigatórios |
| `docs/readme-update` | Documentação final, limpeza estática e roteiro de apresentação |

---

## 🔮 Limitações e Próximos Passos

- [x] Orquestração LangGraph com transição condicional e parada dupla (Implementado)
- [x] Integração HTTP com tratamento de falhas previsíveis e validação Pydantic (Implementado)
- [x] Automação complementar bidirecional no n8n Cloud (Implementado)
- [ ] Persistência de histórico de conversas com `checkpointer` (SQLite/PostgreSQL)
- [ ] Fluxo de aprovação humana (*Human-in-the-Loop*) para operações de escrita (`POST /produtos`)
- [ ] Interface web dedicada para visualização em tempo real do estado do grafo

---

## 🎯 Entregáveis da Avaliação

| Entregável | Link / Localização |
|------------|--------------------|
| 🧠 Núcleo do Agente (LangGraph) | [`agent/graph.py`](agent/graph.py) |
| 🔌 Ferramentas HTTP (API Estoque) | [`agent/tools.py`](agent/tools.py) |
| 🚀 Interface REST (FastAPI) | [`api/main.py`](api/main.py) |
| 💻 Interface Terminal (CLI) | [`cli.py`](cli.py) |
| 🔄 Workflow n8n Exportado | [`n8n/workflow_estoque.json`](n8n/workflow_estoque.json) |
| 🧪 Evidências dos 3 Testes | [`evidencias/RESUMO_TESTES.md`](evidencias/RESUMO_TESTES.md) |
| 📁 Repositório GitHub | [github.com/lwallauer](https://github.com/lwallauer/sctec-estoque-modulo3-agente) |
| 🎬 Vídeo Demonstrativo | [Google Drive](https://drive.google.com/file/d/1ZL58aIMrA489C2R4r_c6M_Jvy64JgAal/view?usp=sharing) (Pressione CTRL + link para abrir) |

---

## 👤 Autor

Projeto desenvolvido por **Leandro Wallauer dos Santos** para o **Projeto Avaliativo do Módulo 3 (Agentes de IA)** da Carreira Tech — Trilha Inteligência Artificial (**SCTEC / SENAI**), consolidando conhecimentos em arquitetura de agentes com LangGraph, modelos fundacionais Google Gemini, integração de APIs REST e automação de fluxos com n8n.