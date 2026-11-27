"""Verificação da Fase 1 — tool x API real do professor (cenários previsíveis).

Uso: python3 tests/fase1_verificacao.py   (com a API de estoque em pé na :8000)
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agent import tools

CENARIOS = [
    ("Sucesso (200)", lambda: tools.consultar_produto("PRD-001")),
    # Código de 3 dígitos inexistente -> erro de negócio 404 produto_nao_encontrado
    ("Produto inexistente (404)", lambda: tools.consultar_produto("PRD-999")),
    # Formato fora do padrão PRD-XXX (4 dígitos ou letras) -> 422 codigo_invalido
    ("Código fora do padrão (422)", lambda: tools.consultar_produto("PED-12")),
    ("Código com 4 dígitos (422)", lambda: tools.consultar_produto("PRD-9999")),
    # Código reservado para simular indisponibilidade -> 503 servico_indisponivel
    ("Indisponibilidade simulada (503)", lambda: tools.consultar_produto("PRD-503")),
    ("Listagem com filtro", lambda: tools.listar_produtos("Periféricos")),
    ("Categorias", lambda: tools.listar_categorias()),
    ("Health da API", lambda: tools.verificar_saude()),
    # Falha de rede: API desligada/URL errada -> erro tratado, sem exceção
    ("API desligada (falha de rede)", None),  # tratado no bloco abaixo
]

if __name__ == "__main__":
    # 1) cenários contra a API real
    for nome, chamada in CENARIOS[:-1]:
        print(f"--- {nome} ---")
        print(json.dumps(chamada(), ensure_ascii=False, indent=2))

    # 2) API desligada: aponta a tool para uma porta livre e espera falha controlada
    print("--- API desligada (falha de rede) ---")
    os.environ["API_ESTOQUE_URL"] = "http://127.0.0.1:59999"
    import importlib

    importlib.reload(tools)
    print(json.dumps(tools.consultar_produto("PRD-001"), ensure_ascii=False, indent=2))
