"""Ferramentas (tools) de consulta à API de Estoque.

Fase 1 do projeto avaliativo: integração com a API simulada do professor
(https://github.com/wangsouza/api-estoque). Cada função faz a chamada HTTP,
verifica o código de status antes de usar o corpo, lê o campo `erro` das
respostas de falha e trata as falhas previsíveis (timeout, API desligada),
conforme orientado na seção 10 do README da API.

Contrato de saída (idêntico para todas as tools — consumido pelos nós do
agente na Fase 2; nenhuma exceção escapa para o grafo):

    Sucesso:    {"ok": True,  "http_status": 200, "dados": {...}}
    Falha HTTP: {"ok": False, "http_status": 404, "erro": "produto_nao_encontrado",
                 "mensagem": "Produto não encontrado."}
    Falha rede: {"ok": False, "http_status": None, "erro": "api_indisponivel",
                 "mensagem": "..."}

A validação do formato do código (`PRD-XXX`) é responsabilidade da API
(fonte única de verdade); a tool apenas repassa o resultado.
"""

from __future__ import annotations

import os
from typing import Any

import httpx
from langchain_core.tools import tool

# ---------------------------------------------------------------------------
# Configuração por variáveis de ambiente (ver .env.example)
# ---------------------------------------------------------------------------
API_ESTOQUE_URL = os.environ.get("API_ESTOQUE_URL", "http://127.0.0.1:8000")
try:
    API_ESTOQUE_TIMEOUT = float(os.environ.get("API_ESTOQUE_TIMEOUT_SEGUNDOS", "5"))
except ValueError:
    API_ESTOQUE_TIMEOUT = 5.0

_TIMEOUT = httpx.Timeout(API_ESTOQUE_TIMEOUT)


def _falha_rede(excecao: httpx.HTTPError) -> dict[str, Any]:
    """Converte uma exceção httpx em falha previsível do contrato."""
    if isinstance(excecao, httpx.TimeoutException):
        motivo = "Tempo limite excedido ao contatar a API de estoque."
    elif isinstance(excecao, httpx.ConnectError):
        motivo = "Não foi possível conectar à API de estoque (serviço desligado ou endereço incorreto)."
    else:
        motivo = "Falha de comunicação com a API de estoque."
    return {"ok": False, "http_status": None, "erro": "api_indisponivel", "mensagem": motivo}


def _resultado(resposta: httpx.Response) -> dict[str, Any]:
    """Verifica o código de status e monta o contrato a partir do corpo JSON."""
    corpo: Any = None
    try:
        corpo = resposta.json()
    except ValueError:
        pass

    if resposta.is_success:
        return {"ok": True, "http_status": resposta.status_code, "dados": corpo}

    # Erros de negócio da API usam {"erro": "...", "mensagem": "..."} (seção 6 do README).
    if isinstance(corpo, dict) and "erro" in corpo:
        return {
            "ok": False,
            "http_status": resposta.status_code,
            "erro": str(corpo.get("erro")),
            "mensagem": str(corpo.get("mensagem", "")),
        }

    return {
        "ok": False,
        "http_status": resposta.status_code,
        "erro": "resposta_inesperada",
        "mensagem": f"A API respondeu HTTP {resposta.status_code} sem o formato de erro esperado.",
    }


def verificar_saude() -> dict[str, Any]:
    """GET /health — verifica se a API de estoque está disponível."""
    try:
        with httpx.Client(timeout=_TIMEOUT) as cliente:
            resposta = cliente.get(f"{API_ESTOQUE_URL}/health")
    except httpx.HTTPError as excecao:
        return _falha_rede(excecao)
    return _resultado(resposta)


def consultar_produto(codigo: str) -> dict[str, Any]:
    """GET /produtos/{codigo} — consulta um produto pelo código (ex.: 'PRD-001').

    Respostas possíveis da API: 200, 404 (inexistente), 422 (formato inválido)
    e 503 (indisponibilidade simulada com o código reservado 'PRD-503').
    """
    try:
        with httpx.Client(timeout=_TIMEOUT) as cliente:
            resposta = cliente.get(f"{API_ESTOQUE_URL}/produtos/{codigo}")
    except httpx.HTTPError as excecao:
        return _falha_rede(excecao)
    return _resultado(resposta)


def listar_produtos(categoria: str | None = None) -> dict[str, Any]:
    """GET /produtos — lista produtos, com filtro opcional por categoria."""
    try:
        with httpx.Client(timeout=_TIMEOUT) as cliente:
            resposta = cliente.get(
                f"{API_ESTOQUE_URL}/produtos",
                params={"categoria": categoria} if categoria else None,
            )
    except httpx.HTTPError as excecao:
        return _falha_rede(excecao)
    return _resultado(resposta)


def listar_categorias() -> dict[str, Any]:
    """GET /categorias — lista as categorias existentes no estoque."""
    try:
        with httpx.Client(timeout=_TIMEOUT) as cliente:
            resposta = cliente.get(f"{API_ESTOQUE_URL}/categorias")
    except httpx.HTTPError as excecao:
        return _falha_rede(excecao)
    return _resultado(resposta)


# ---------------------------------------------------------------------------
# Wrappers @tool — a interface que o LLM enxerga (nome, docstring e assinatura
# são a descrição que o modelo usa para decidir quando chamar cada tool).
# A lógica HTTP é exatamente a das funções acima; aqui só se adapta a interface.
# ---------------------------------------------------------------------------


@tool
def consultar_produto_estoque(codigo: str) -> dict[str, Any]:
    """Consulta um produto da API de estoque pelo código (formato PRD-XXX, três dígitos, ex.: PRD-001).

    Retorna quantidade_atual, estoque_minimo, categoria e unidade. Use esta
    ferramenta ANTES de afirmar qualquer situação de estoque de um produto.
    Se retornar "ok": false, informe o erro ao usuário sem inventar dados.
    """
    return consultar_produto(codigo)


@tool
def listar_produtos_estoque(categoria: str = "") -> dict[str, Any]:
    """Lista produtos do estoque, opcionalmente filtrando por categoria.

    Use para perguntas que envolvem vários produtos (ex.: "quais produtos
    estão com estoque baixo?"). Categorias disponíveis podem ser obtidas
    pelos próprios resultados das consultas. Deixe `categoria` vazio para
    listar todos os produtos.
    """
    return listar_produtos(categoria or None)
