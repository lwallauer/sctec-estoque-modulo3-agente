"""Interface FastAPI do agente — mesmo grafo usado pela CLI (Fase 3).

- GET  /health    : verificação de disponibilidade da aplicação.
- POST /consultar : recebe uma pergunta em linguagem natural, executa o grafo
  LangGraph (LLM Gemini + ferramentas HTTP) e devolve a resposta fundamentada.
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from agent import __version__

load_dotenv()

app = FastAPI(
    title="Agente de Análise de Estoque — SCTEC Módulo 3",
    version=__version__,
    description="Agente LangGraph (Gemini) que consulta a API de estoque e analisa a situação de cada produto.",
)


class PerguntaRequest(BaseModel):
    pergunta: str = Field(min_length=1, description="Solicitação em linguagem natural.")


class RespostaAgente(BaseModel):
    pergunta: str
    resposta: str
    passos: int = Field(description="Execuções do nó 'agente' (encerramento controlado).")
    n8n: dict | None = Field(default=None, description="Retorno da automação complementar n8n.")


@app.get("/health")
def health() -> dict[str, str]:
    """Verificação de disponibilidade da aplicação."""
    return {"status": "ok", "service": "agente-estoque", "version": __version__}


@app.post("/consultar", response_model=RespostaAgente)
def consultar(corpo: PerguntaRequest) -> RespostaAgente:
    """Executa o agente para a pergunta informada."""
    from agent.graph import consultar as consultar_agente

    try:
        resultado = consultar_agente(corpo.pergunta)
    except RuntimeError as erro:
        # Ex.: GOOGLE_API_KEY ausente — falha de configuração, não de execução.
        raise HTTPException(status_code=503, detail=str(erro)) from erro
    return RespostaAgente(**resultado)
