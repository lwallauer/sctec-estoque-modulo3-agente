"""Integração complementar com n8n (requisito 4.4 do PDF avaliativo).

Envia o resultado da análise concluída pelo LangGraph para o Webhook do n8n
(POST /analise-concluida com Header Auth X-Aula-Token) e retorna a resposta
processada pelo workflow. Se N8N_WEBHOOK_URL não estiver definida, retorna None
sem afetar a execução offline do agente.
"""

from __future__ import annotations

import json
import os
from typing import Any

import httpx
from langchain_core.messages import AnyMessage, ToolMessage


def extrair_payload_analise(pergunta: str, resposta: str, messages: list[AnyMessage]) -> dict[str, Any]:
    """Extrai dados do produto consultado (se houver) e classifica o campo `alerta`."""
    produto: dict[str, Any] = {}
    for msg in reversed(messages):
        if isinstance(msg, ToolMessage):
            conteudo = msg.content
            if isinstance(conteudo, str):
                try:
                    conteudo = json.loads(conteudo)
                except ValueError:
                    continue
            if isinstance(conteudo, dict) and conteudo.get("ok") and isinstance(conteudo.get("dados"), dict):
                dados = conteudo["dados"]
                if "codigo" in dados and "quantidade_atual" in dados:
                    produto = dados
                    break

    if not produto:
        return {
            "pergunta": pergunta,
            "resposta": resposta,
            "alerta": "sem_produto",
            "codigo": None,
            "nome": None,
            "quantidade_atual": None,
            "estoque_minimo": None,
        }

    qtd = produto.get("quantidade_atual", 0)
    minimo = produto.get("estoque_minimo", 0)
    if qtd == 0:
        alerta = "esgotado"
    elif qtd < minimo:
        alerta = "estoque_baixo"
    elif qtd == minimo:
        alerta = "nivel_minimo"
    else:
        alerta = "disponivel"

    return {
        "pergunta": pergunta,
        "resposta": resposta,
        "alerta": alerta,
        "codigo": produto.get("codigo"),
        "nome": produto.get("nome"),
        "quantidade_atual": qtd,
        "estoque_minimo": minimo,
    }


def notificar_n8n(payload: dict[str, Any]) -> dict[str, Any] | None:
    """Envia o payload ao Webhook do n8n e devolve o JSON de resposta."""
    url = os.environ.get("N8N_WEBHOOK_URL", "").strip()
    if not url:
        return None

    token = os.environ.get("N8N_WEBHOOK_TOKEN", "sctec-mod3-token").strip()
    headers = {"X-Aula-Token": token, "Content-Type": "application/json"}

    try:
        with httpx.Client(timeout=5.0) as cliente:
            resp = cliente.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            return resp.json()
    except Exception as erro:
        return {"ok": False, "erro": "n8n_indisponivel", "detalhe": str(erro)}