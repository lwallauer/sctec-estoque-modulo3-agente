"""Montagem do grafo LangGraph do agente (requisito 4.2 do PDF avaliativo).

Topologia:

    START ──▶ agente ──(rotear)──▶ ferramentas ──▶ agente ...
                 │                    (ToolNode: chamada HTTP real)
                 └──(rotear)──▶ END

A transição condicional é a função `rotear` (agent/nodes.py): ferramentas
quando o LLM solicita uma chamada; END quando responde diretamente ou ao
atingir o limite de passos (encerramento controlado).

O LLM é criado sob demanda (lazy): `GOOGLE_API_KEY` é lida do ambiente —
nunca commitada (ver `.env.example` e `.gitignore`).
"""

from __future__ import annotations

import os

from dotenv import load_dotenv
from langchain_core.messages import SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import StateGraph, START, END
from langgraph.graph.state import CompiledStateGraph
from langgraph.prebuilt import ToolNode

from agent import prompts, tools
from agent.nodes import MAX_PASSOS, no_agente, rotear
from agent.state import EstadoAgente

# Ferramentas que o LLM pode chamar (wrappers @tool definidos em agent/tools.py).
FERRAMENTAS = [tools.consultar_produto_estoque, tools.listar_produtos_estoque]


def criar_llm() -> ChatGoogleGenerativeAI:
    """Instancia o LLM Gemini. Exige GOOGLE_API_KEY no ambiente.

    Configurável via LLM_MODEL (padrão: gemini-2.5-flash).
    """
    load_dotenv(override=True)
    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError(
            "GOOGLE_API_KEY não configurada. Copie .env.example para .env e "
            "preencha a chave (nunca commite o arquivo .env)."
        )
    modelo = os.environ.get("LLM_MODEL", "gemini-2.5-flash")
    kwargs = {"model": modelo, "api_key": api_key}
    if not modelo.startswith("gemini-3"):
        kwargs["temperature"] = 0.2
    return ChatGoogleGenerativeAI(**kwargs)


def montar_grafo(llm=None) -> CompiledStateGraph:
    """Monta e compila o grafo. O parâmetro `llm` permite injetar um modelo
    simulado nos testes offline (sem chave e sem rede)."""
    modelo = llm if llm is not None else criar_llm()
    llm_com_ferramentas = modelo.bind_tools(FERRAMENTAS)

    grafo = StateGraph(EstadoAgente)
    grafo.add_node("agente", no_agente(llm_com_ferramentas))
    grafo.add_node("ferramentas", ToolNode(FERRAMENTAS))

    grafo.add_edge(START, "agente")
    # Transição condicional (agente -> ferramentas | END) e retorno do nó de
    # ferramentas ao agente, que formula a resposta final com os dados obtidos.
    grafo.add_conditional_edges("agente", rotear, {"ferramentas": "ferramentas", END: END})
    grafo.add_edge("ferramentas", "agente")

    return grafo.compile()


def consultar(pergunta: str, llm=None) -> dict:
    """Executa o grafo para uma pergunta e devolve o estado final.

    `recursion_limit` do LangGraph como segunda barreira de segurança —
    redundante de propósito com MAX_PASSOS (defesa em camadas).
    """
    grafo = montar_grafo(llm)
    resultado = grafo.invoke(
        {
            "messages": [SystemMessage(content=prompts.PROMPT_SISTEMA), ("human", pergunta)],
            "passos": 0,
        },
        config={"recursion_limit": MAX_PASSOS * 2 + 2},
    )
    return {
        "pergunta": pergunta,
        "resposta": resultado["messages"][-1].content,
        "passos": resultado["passos"],
    }
def _extrair_texto(conteudo) -> str:
    """Converte o content da AIMessage (str ou lista de blocos Gemini) em texto limpo."""
    if isinstance(conteudo, str):
        return conteudo
    if isinstance(conteudo, list):
        partes = [
            bloco.get("text", "")
            for bloco in conteudo
            if isinstance(bloco, dict) and bloco.get("type") == "text"
        ]
        return "\n".join(p for p in partes if p).strip()
    return str(conteudo)


from agent.n8n_client import extrair_payload_analise, notificar_n8n


def consultar(pergunta: str, llm=None) -> dict:
    """Executa o grafo para uma pergunta e devolve o estado final."""
    grafo = montar_grafo(llm)
    resultado = grafo.invoke(
        {
            "messages": [SystemMessage(content=prompts.PROMPT_SISTEMA), ("human", pergunta)],
            "passos": 0,
        },
        config={"recursion_limit": MAX_PASSOS * 2 + 2},
    )
    resposta_texto = _extrair_texto(resultado["messages"][-1].content)
    payload_n8n = extrair_payload_analise(pergunta, resposta_texto, resultado["messages"])
    retorno_n8n = notificar_n8n(payload_n8n) if llm is None else None

    return {
        "pergunta": pergunta,
        "resposta": resposta_texto,
        "passos": resultado["passos"],
        "n8n": retorno_n8n,
    }