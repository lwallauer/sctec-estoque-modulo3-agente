"""Gera evidências verificáveis dos 3 cenários obrigatórios (Seção 4.6 das Diretrizes).

Pré-requisitos em execução:
- API de Estoque (professor): http://127.0.0.1:8000
- API do Agente (FastAPI):    http://127.0.0.1:8001
- Workflow n8n Cloud ativo

Uso: python tests/gerar_evidencias.py
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import httpx

AGENTE_URL = "http://127.0.0.1:8001/consultar"
BASE_EVIDENCIAS = Path(__file__).resolve().parent.parent / "evidencias"

CENARIOS = [
    {
        "pasta": "cenario1_analise_estoque",
        "titulo": "Cenário 1 — Análise de estoque de produto existente",
        "entrada": {"pergunta": "Como está o estoque do PRD-001?"},
        "resultado_esperado": (
            "Consultar GET /produtos/PRD-001 na API de estoque, identificar "
            "quantidade_atual (5) < estoque_minimo (10), classificar como 'estoque baixo' "
            "em 2 execuções do nó agente e acionar alerta no workflow n8n."
        ),
    },
    {
        "pasta": "cenario2_produto_inexistente",
        "titulo": "Cenário 2 — Consulta de produto inexistente",
        "entrada": {"pergunta": "Verifique o estoque do produto PRD-999"},
        "resultado_esperado": (
            "Consultar GET /produtos/PRD-999, receber HTTP 404 (produto_nao_encontrado), "
            "tratar a falha de forma controlada e informar o usuário sem inventar dados."
        ),
    },
    {
        "pasta": "cenario3_pergunta_conceitual",
        "titulo": "Cenário 3 — Pergunta conceitual (comportamento alternativo sem API)",
        "entrada": {"pergunta": "O que significa estoque baixo e quando devo repor um produto?"},
        "resultado_esperado": (
            "Responder diretamente a partir do conhecimento conceitual em 1 única execução "
            "do nó agente, sem realizar chamada desnecessária à API de estoque."
        ),
    },
]


def main() -> None:
    BASE_EVIDENCIAS.mkdir(parents=True, exist_ok=True)
    linhas_md = [
        "# Evidências dos Testes Obrigatórios (Seção 4.6)\n",
        f"Data/Hora (UTC): `{datetime.now(timezone.utc).isoformat()}`\n",
    ]

    with httpx.Client(timeout=30.0) as cliente:
        for item in CENARIOS:
            resp = cliente.post(AGENTE_URL, json=item["entrada"])
            resp.raise_for_status()
            observado = resp.json()

            pasta_destino = BASE_EVIDENCIAS / item["pasta"]
            pasta_destino.mkdir(parents=True, exist_ok=True)

            registro = {
                "cenario": item["titulo"],
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "endpoint_testado": AGENTE_URL,
                "entrada": item["entrada"],
                "resultado_esperado": item["resultado_esperado"],
                "resultado_observado": observado,
            }

            arquivo_json = pasta_destino / "resultado.json"
            arquivo_json.write_text(
                json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8"
            )

            linhas_md.append(f"## {item['titulo']}\n")
            linhas_md.append(f"- **Entrada:** `{json.dumps(item['entrada'], ensure_ascii=False)}`\n")
            linhas_md.append(f"- **Resultado esperado:** {item['resultado_esperado']}\n")
            linhas_md.append(f"- **Execuções do nó agente:** `{observado.get('passos')}`\n")
            linhas_md.append(f"- **Evidência técnica:** `evidencias/{item['pasta']}/resultado.json`\n")
            linhas_md.append("**Resultado observado:**\n\n```json\n")
            linhas_md.append(json.dumps(observado, ensure_ascii=False, indent=2))
            linhas_md.append("\n```\n\n---\n")

            print(f"[OK] {item['titulo']} -> salvo em {arquivo_json}")

    resumo_path = BASE_EVIDENCIAS / "RESUMO_TESTES.md"
    resumo_path.write_text("".join(linhas_md), encoding="utf-8")
    print(f"\nResumo consolidado salvo em: {resumo_path}")


if __name__ == "__main__":
    main()