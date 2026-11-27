# 🤖 SCTEC — Módulo 3: Agente de Análise de Estoque (LangGraph + Gemini + n8n)

[![Status](https://img.shields.io/badge/Status-Em%20desenvolvimento-yellow)](#-status-do-desenvolvimento)
[![Python](https://img.shields.io/badge/Python-3.11%2B-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/API-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/Agente-LangGraph-1C3C3C.svg)](https://langchain-ai.github.io/langgraph/)
[![Gemini](https://img.shields.io/badge/LLM-Google%20Gemini-4285F4.svg)](https://ai.google.dev/)
[![n8n](https://img.shields.io/badge/Automa%C3%A7%C3%A3o-n8n-EA4B71.svg)](https://n8n.io/)

**Projeto avaliativo — Módulo 3 (Agentes de IA)** | Trilha SCTEC · entrega **individual**.

Agente de IA construído com **Python + LangGraph + Google Gemini** que interpreta solicitações
em linguagem natural, consulta uma **API de estoque simulada** por meio de ferramentas (*tools*)
e produz análises fundamentadas nos dados obtidos (disponível / no mínimo / baixo / esgotado),
com automação complementar em **n8n** — sem substituir o fluxo principal do LangGraph.

> **API de estoque (fonte de dados):** [wangsouza/api-estoque](https://github.com/wangsouza/api-estoque)
> — repositório oficial disponibilizado pelo professor. O agente **não faz parte** dela; este
> repositório contém apenas a solução do aluno.

---

## 📚 Sumário

- [🎯 Objetivo](#-objetivo)
- [🧠 Arquitetura](#-arquitetura)
- [🗂️ Estrutura do Repositório](#️-estrutura-do-repositório)
- [⚙️ Tecnologias](#️-tecnologias)
- [🚀 Como Executar](#-como-executar)
  - [Opção A — nativa](#opção-a--execução-nativa)
  - [Opção B — Docker Desktop](#opção-b--docker-desktop)
- [💬 Modos de Uso (endpoint e CLI)](#-modos-de-uso)
- [🧪 Testes](#-testes)
- [🔌 Integração n8n](#-integração-n8n)
- [🔒 Segurança e Credenciais](#-segurança-e-credenciais)
- [⚠️ Limitações](#️-limitações)
- [📍 Status do Desenvolvimento](#-status-do-desenvolvimento)
- [👤 Autor](#-autor)

---

## 🎯 Objetivo

Receber solicitações em linguagem natural, consultar a API de estoque por meio de ferramentas
e identificar a situação de cada produto segundo critérios explícitos:

| Situação | Regra (aplicada sobre os dados da API) |
|---|---|
| `esgotado` | `quantidade_atual == 0` |
| `estoque baixo` | `0 < quantidade_atual < estoque_minimo` |
| `no nível mínimo` | `quantidade_atual == estoque_minimo` (limite de atenção) |
| `disponível` | `quantidade_atual > estoque_minimo` |

Perguntas conceituais são respondidas **sem** chamar a API; produtos inexistentes e falhas da
API são informados com clareza, sem invenção de dados.

## 🧠 Arquitetura

```
                        ┌──────────────────────────────────────────────┐
   Usuário              │              Aplicação (agente)              │         API de Estoque
┌───────────┐   HTTP    │  ┌────────┐    ┌───────────────────────┐     │  HTTP    ┌──────────────┐
│  FastAPI  │──────────▶│  │  CLI   │───▶│   Grafo LangGraph     │────▶│─────────▶│  api-estoque │
│ /consultar│           │  └────────┘    │  ┌─────┐    ┌───────┐  │     │  tools   │  (professor) │
│  (POST)   │◀──────────│                │  │agente│──▶│tools  │  │     │◀─────────│  :8000       │
└───────────┘   JSON    │                │  └─────┘◀───└───────┘  │     │  JSON    └──────────────┘
                        │                │   (condicional) (ToolNode)│    │
                        │                └───────────────────────┘     │
                        │        LLM: Google Gemini                    │      n8n (Fase 4)
                        │        Tools: agent/tools.py                 │◀─── automação
                        └──────────────────────────────────────────────┘      complementar
```

- **Nó `agente`** — invoca o LLM (Gemini) com as ferramentas vinculadas; o modelo decide
  *quando* consultar a API.
- **Transição condicional** (`agent/nodes.py::rotear`) — segue para as ferramentas quando o
  LLM solicita uma chamada; encerra quando responde diretamente **ou** ao atingir
  `AGENTE_MAX_PASSOS` (condição de parada explícita — sem loops de tool-calling).
- **Nó `ferramentas`** (`ToolNode`) — executa a chamada HTTP real com `httpx`, timeout curto,
  verificação de código de status e leitura do campo `erro` da API.
- **Ações sensíveis** — o fluxo do agente é somente leitura (`GET`); cadastro (`POST`) não é
  exposto ao agente (exigência de confirmação humana do edital).

## 🗂️ Estrutura do Repositório

```
sctec-estoque-modulo3-agente/
├── agent/                        # Núcleo do agente
│   ├── state.py                  #   Estado compartilhado do grafo (TypedDict)
│   ├── nodes.py                  #   Nós + transição condicional + condição de parada
│   ├── graph.py                  #   Montagem/compilação do grafo LangGraph
│   ├── tools.py                  #   Tools HTTP → API de estoque (contrato único de saída)
│   └── prompts.py                #   Papel, objetivo, contexto e restrições do agente
├── api/
│   └── main.py                   # Entrypoint FastAPI (GET /health, POST /consultar)
├── cli.py                        # Interface de terminal (mesmo grafo do endpoint)
├── tests/
│   ├── test_agente.py            # Testes offline (LLM simulado — sem chave, sem rede)
│   └── fase1_verificacao.py      # Verificação das tools contra a API real
├── n8n/                          # (Fase 4) workflow exportado + evidência de execução
├── evidencias/                   # (Fase 5) 3 cenários de teste com evidências
├── .env.example                  # Variáveis de ambiente de exemplo (sem segredos)
├── .gitignore                    # .env e artefatos locais fora do Git
├── Dockerfile                    # Imagem da aplicação
├── docker-compose.yml            # Aplicação (:8001) + n8n (:5678)
├── requirements.txt
└── README.md
```

## ⚙️ Tecnologias

| Camada | Tecnologia |
|---|---|
| Agente / Orquestração | **LangGraph** (`StateGraph`, transição condicional, `ToolNode`) |
| LLM | **Google Gemini** via `langchain-google-genai` (`ChatGoogleGenerativeAI`) |
| Ferramentas | `langchain-core` `@tool` + `httpx` (chamada HTTP com timeout) |
| Interface | **FastAPI** (endpoint) e **CLI** (terminal) |
| Automação | **n8n** (Docker Desktop) |
| Testes | `pytest` (offline, LLM simulado) |

## 🚀 Como Executar

### Pré-requisito: API de estoque do professor

```bash
git clone https://github.com/wangsouza/api-estoque.git
cd api-estoque
python -m venv .venv
source .venv/bin/activate          # Linux/macOS
.\.venv\Scripts\Activate.ps1       # Windows PowerShell
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

> **Windows PowerShell 5.1** não aceita `&&` como separador de comandos —
> execute um comando por linha (ou separe com `;`). Se a ativação do ambiente
> for bloqueada pela política de execução, rode uma vez
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (ou, só para a sessão
> atual, `Set-ExecutionPolicy -Scope Process Bypass`).

### Configuração (obrigatória)

```bash
cp .env.example .env    # Linux/macOS — preencha GOOGLE_API_KEY (Google AI Studio)
```

```powershell
Copy-Item .env.example .env   # Windows PowerShell — preencha GOOGLE_API_KEY
```

> A chave é lida do ambiente. Com o arquivo `.env` preenchido, o `python-dotenv`
> (usado por `api/main.py` e `cli.py`) já o carrega — não é preciso `export`.
> Alternativa por sessão do PowerShell: `$env:GOOGLE_API_KEY="sua-chave"`.

| Variável | Padrão | Função |
|---|---|---|
| `GOOGLE_API_KEY` | — | Chave do Gemini (**obrigatória**, nunca commitada) |
| `LLM_MODEL` | `gemini-3.5-flash-lite` | Modelo do Gemini |
| `AGENTE_MAX_PASSOS` | `6` | Condição de parada do grafo |
| `API_ESTOQUE_URL` | `http://127.0.0.1:8000` | Endereço da API de estoque |
| `API_ESTOQUE_TIMEOUT_SEGUNDOS` | `5` | Timeout das chamadas HTTP |

### Opção A — execução nativa

```powershell
# Windows PowerShell — um comando por linha ('&&' não é válido no PS 5.1)
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Modo 1 — endpoint FastAPI (Swagger em /docs)
uvicorn api.main:app --host 0.0.0.0 --port 8001

# Modo 2 — CLI
python cli.py "Como está o estoque do PRD-001?"
python cli.py        # modo interativo
```

```bash
# Linux/macOS
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Modo 1 — endpoint FastAPI (Swagger em /docs)
uvicorn api.main:app --host 0.0.0.0 --port 8001

# Modo 2 — CLI
python cli.py "Como está o estoque do PRD-001?"
python cli.py        # modo interativo
```

### Opção B — Docker Desktop

```bash
docker compose up --build
# Aplicação:  http://127.0.0.1:8001/docs
# n8n:        http://127.0.0.1:5678
```

No contêiner, a aplicação alcança a API de estoque (rodando na máquina host) por
`host.docker.internal` — já configurado no `docker-compose.yml`.

## 💬 Modos de Uso

**Endpoint** (`POST /consultar`):

```bash
curl -X POST http://127.0.0.1:8001/consultar \
  -H "Content-Type: application/json" \
  -d '{"pergunta": "Como está a situação do estoque do PRD-001?"}'
```

```json
{
  "pergunta": "Como está a situação do estoque do PRD-001?",
  "resposta": "PRD-001 (Mouse sem fio): quantidade atual 5 un, estoque mínimo 10 un — estoque baixo.",
  "passos": 2
}
```

**CLI:**

```text
$ python cli.py "Quais produtos estão com estoque baixo?"
Agente: ... (análise fundamentada na listagem consultada)
(execuções do nó agente: 2)
```

## 🧪 Testes

```bash
pytest -q
```

Os testes rodam **offline** (LLM simulado — não exigem chave nem rede) e cobrem:
resposta conceitual sem ferramenta, fluxo completo com ferramenta, encerramento
controlado por limite de passos e o contrato do endpoint (incluindo 422 para corpo
inválido). `tests/fase1_verificacao.py` valida as tools contra a **API real** do
professor (requer a API em pé na `:8000`).

## 🔌 Integração n8n

*(Fase 4 — em desenvolvimento)* Automação complementar: webhook recebe o resultado
da análise e notifica estoque baixo. O workflow será entregue como JSON exportado
(`n8n/workflow_estoque.json`) com evidência de execução. O n8n sobe junto pela
Opção B (`docker compose up`).

## 🔒 Segurança e Credenciais

- `GOOGLE_API_KEY` vive **apenas** no `.env` (ignorado pelo Git); `.env.example` documenta
  as variáveis sem valores.
- Nenhum segredo aparece em logs ou respostas.
- A API de estoque não tem autenticação (bem documentado pelo professor); por isso o agente
  opera **somente com leitura** e todo o ecossistema roda em `localhost`.
- O n8n roda com cookie não seguro **apenas** para desenvolvimento local (`N8N_SECURE_COOKIE=false`).

## ⚠️ Limitações

- Dados fictícios e localidade-dependentes: a análise vale para o estado atual da base
  da API (restaurável pelo script do professor).
- O LLM pode formular respostas diferentes para a mesma pergunta (temperatura 0.2 reduz,
  mas não elimina, a variação).
- O critério de situação de estoque é fixo (tabela do objetivo) — não há configuração de
  faixas personalizadas.
- Sem memória entre execuções: cada pergunta inicia um grafo novo (conversa não persiste).
- A automação n8n depende da aplicação estar acessível em `localhost` (n8n Cloud não alcança
  a API local — orientação da própria documentação da API).

## 📍 Status do Desenvolvimento

- [x] Fase 0 — estrutura, Docker, `.env.example`, `.gitignore`
- [x] Fase 1 — tools HTTP com tratamento de falhas (verificadas contra a API real)
- [x] Fase 2 — estado, nós, grafo LangGraph, transição condicional e parada
- [x] Fase 3 — interface dupla (endpoint FastAPI + CLI) e testes offline
- [ ] Fase 4 — workflow n8n + JSON exportado + evidência de execução
- [ ] Fase 5 — evidências dos 3 cenários de teste
- [ ] Fase 6 — vídeo demonstrativo (≤ 5 min) e submissão no AVA (até 30/11/2026, 22h)

## 👤 Autor

**Lucas Wallauer** — entrega individual.
Desenvolvimento em branches `feat/*` → `develop` → `main` (mesmo fluxo do
[Módulo 2](https://github.com/lwallauer/sctec-mnist-modulo2-api)).
