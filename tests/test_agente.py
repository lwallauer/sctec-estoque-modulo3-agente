"""Testes do agente — rodam OFFLINE: LLM simulado, sem chave e sem rede.

A API de estoque real não é necessária: quando está fora do ar, a ferramenta
devolve falha controlada ({"ok": False, ...}) e o grafo conclui normalmente.

Uso: pytest -q
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_core.messages import AIMessage

from agent import graph as grafo_mod
from agent.nodes import MAX_PASSOS, rotear


class LlmFalso:
    """Substituto do ChatGoogleGenerativeAI: devolve respostas roteirizadas."""

    def __init__(self, respostas: list[AIMessage]):
        self._respostas = list(respostas)

    def bind_tools(self, ferramentas):  # mesma interface usada em montar_grafo
        return self

    def invoke(self, mensagens):
        if self._respostas:
            return self._respostas.pop(0)
        return AIMessage(content="Sem resposta roteirizada.")


def _chamada(nome: str, args: dict, id_chamada: str) -> AIMessage:
    return AIMessage(content="", tool_calls=[{"name": nome, "args": args, "id": id_chamada}])


# ---------------------------------------------------------------------------
# Cenário A — pergunta conceitual: o LLM responde sem chamar ferramenta
# ---------------------------------------------------------------------------
def test_resposta_conceitual_sem_ferramenta():
    resultado = grafo_mod.consultar(
        "O que significa estoque baixo?",
        llm=LlmFalso([AIMessage(content="Estoque baixo é quando a quantidade atual fica abaixo do mínimo.")]),
    )
    assert resultado["passos"] == 1
    assert "abaixo do mínimo" in resultado["resposta"]


# ---------------------------------------------------------------------------
# Cenário B — fluxo completo com ferramenta: agente -> ferramentas -> agente
# (a chamada HTTP é real; com a API fora do ar a falha é controlada e o
#  grafo igualmente conclui — comportamento verificado em ambos os casos)
# ---------------------------------------------------------------------------
def test_fluxo_com_ferramenta():
    resultado = grafo_mod.consultar(
        "Como está o estoque do PRD-001?",
        llm=LlmFalso(
            [
                _chamada("consultar_produto_estoque", {"codigo": "PRD-001"}, "chamada_1"),
                AIMessage(content="PRD-001 (Mouse sem fio): situação analisada com base na consulta."),
            ]
        ),
    )
    assert resultado["passos"] == 2  # nó agente executou 2 vezes (antes e após a tool)
    assert "PRD-001" in resultado["resposta"]


# ---------------------------------------------------------------------------
# Cenário C — encerramento controlado: limite de passos força END
# ---------------------------------------------------------------------------
def test_limite_de_passos_encerra():
    estado = {
        "messages": [_chamada("consultar_produto_estoque", {"codigo": "PRD-001"}, "chamada_x")],
        "passos": MAX_PASSOS,
    }
    assert rotear(estado) == "__end__"


# ---------------------------------------------------------------------------
# Endpoint FastAPI — contrato e erro de configuração (TestClient, offline)
# ---------------------------------------------------------------------------
def test_endpoint_consultar(monkeypatch):
    from fastapi.testclient import TestClient

    from api.main import app

    def fake_consultar(pergunta: str, llm=None):
        return {"pergunta": pergunta, "resposta": "ok simulado", "passos": 1}

    monkeypatch.setattr(grafo_mod, "consultar", fake_consultar)
    cliente = TestClient(app)
    resposta = cliente.post("/consultar", json={"pergunta": "teste"})
    assert resposta.status_code == 200
    corpo = resposta.json()
    assert corpo["pergunta"] == "teste"
    assert corpo["resposta"] == "ok simulado"
    assert corpo["passos"] == 1


def test_endpoint_valida_corpo_vazio():
    from fastapi.testclient import TestClient

    from api.main import app

    cliente = TestClient(app)
    resposta = cliente.post("/consultar", json={"pergunta": ""})
    assert resposta.status_code == 422


def test_health_endpoint():
    from fastapi.testclient import TestClient

    from api.main import app

    cliente = TestClient(app)
    resposta = cliente.get("/health")
    assert resposta.status_code == 200
    assert resposta.json()["status"] == "ok"
