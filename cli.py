"""Interface CLI do agente — mesmo grafo usado pelo endpoint FastAPI.

Uso:
    python cli.py "Como está o estoque do PRD-001?"
    python cli.py            # modo interativo
"""

from __future__ import annotations

import sys

from dotenv import load_dotenv


def main() -> None:
    load_dotenv()

    from agent.graph import consultar

    if len(sys.argv) > 1:
        perguntas = [" ".join(sys.argv[1:])]
    else:
        perguntas = None

    if perguntas is None:
        print("Agente de Análise de Estoque — digite sua pergunta (vazio para sair).")
        while True:
            try:
                pergunta = input("\nVocê: ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nEncerrado.")
                return
            if not pergunta:
                return
            _responder(pergunta)
    else:
        for pergunta in perguntas:
            _responder(pergunta)


def _responder(pergunta: str) -> None:
    from agent.graph import consultar

    print(f"\nVocê: {pergunta}")
    try:
        resultado = consultar(pergunta)
    except RuntimeError as erro:  # GOOGLE_API_KEY ausente, p.ex.
        print(f"\n[erro de configuração] {erro}")
        sys.exit(2)
    print(f"\nAgente: {resultado['resposta']}")
    print(f"(execuções do nó agente: {resultado['passos']})")


if __name__ == "__main__":
    main()
