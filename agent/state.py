"""Estado compartilhado do grafo (requisito 4.2 do PDF avaliativo)."""

from __future__ import annotations

from typing import Annotated, TypedDict

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class EstadoAgente(TypedDict):
    """Estado compartilhado entre os nós do grafo.

    - `messages`: histórico da conversa (anexado a cada atualização via add_messages).
    - `passos`: número de execuções do nó "agente" — base da condição de
      encerramento controlado (evita loop infinito de chamadas de ferramenta).
    """

    messages: Annotated[list[AnyMessage], add_messages]
    passos: int
