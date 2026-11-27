"""Nós do grafo e função de roteamento (requisitos 4.2 e 4.5 do PDF avaliativo).

- nó "agente": invoca o LLM (com ferramentas vinculadas) e incrementa `passos`.
- nó "ferramentas": executado pelo ToolNode do LangGraph (chamada HTTP real).
- rotear(): transição condicional — segue para as ferramentas se o LLM pediu
  uma chamada; encerra caso contrário ou ao atingir o limite de passos
  (condição de parada explícita, evitando loops de tool-calling).
"""

from __future__ import annotations

import os

from langchain_core.messages import AIMessage
from langgraph.graph import END

from agent.state import EstadoAgente

try:
    MAX_PASSOS = max(1, int(os.environ.get("AGENTE_MAX_PASSOS", "6")))
except ValueError:
    MAX_PASSOS = 6


def no_agente(llm):
    """Fábrica do nó "agente": fecha o LLM (já com ferramentas vinculadas)."""

    def _executar(estado: EstadoAgente) -> dict:
        resposta = llm.invoke(estado["messages"])
        return {"messages": [resposta], "passos": estado.get("passos", 0) + 1}

    return _executar


def rotear(estado: EstadoAgente) -> str:
    """Transição condicional: 'ferramentas' ou END.

    Encerramento controlado: se o limite de passos for atingido, o grafo
    encerra mesmo que o LLM ainda peça outra chamada de ferramenta.
    """
    if estado.get("passos", 0) >= MAX_PASSOS:
        return END
    ultima: AIMessage = estado["messages"][-1]
    if getattr(ultima, "tool_calls", None):
        return "ferramentas"
    return END
