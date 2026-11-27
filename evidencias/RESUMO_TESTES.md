# Evidências dos Testes Obrigatórios (Seção 4.6)
Data/Hora (UTC): `2026-11-27T00:58:01.439512+00:00`
## Cenário 1 — Análise de estoque de produto existente
- **Entrada:** `{"pergunta": "Como está o estoque do PRD-001?"}`
- **Resultado esperado:** Consultar GET /produtos/PRD-001 na API de estoque, identificar quantidade_atual (5) < estoque_minimo (10), classificar como 'estoque baixo' em 2 execuções do nó agente e acionar alerta no workflow n8n.
- **Execuções do nó agente:** `2`
- **Evidência técnica:** `evidencias/cenario1_analise_estoque/resultado.json`
**Resultado observado:**

```json
{
  "pergunta": "Como está o estoque do PRD-001?",
  "resposta": "O produto **PRD-001** (Mouse sem fio, Categoria: Periféricos) possui atualmente **5 unidades** em estoque, sendo que o estoque mínimo estabelecido é de **10 unidades**.\n\n**Situação do estoque:** Estoque baixo (pois a quantidade atual é maior que 0, mas menor que o estoque mínimo).",
  "passos": 2,
  "n8n": {
    "notificacao_enviada": true,
    "nivel_alerta": "CRITICO_ESTOQUE_BAIXO",
    "mensagem_alerta": "ALERTA DE REPOSICAO: Produto PRD-001 (Mouse sem fio) com 5 unidades (minimo exigido: 10)."
  }
}
```

---
## Cenário 2 — Consulta de produto inexistente
- **Entrada:** `{"pergunta": "Verifique o estoque do produto PRD-999"}`
- **Resultado esperado:** Consultar GET /produtos/PRD-999, receber HTTP 404 (produto_nao_encontrado), tratar a falha de forma controlada e informar o usuário sem inventar dados.
- **Execuções do nó agente:** `2`
- **Evidência técnica:** `evidencias/cenario2_produto_inexistente/resultado.json`
**Resultado observado:**

```json
{
  "pergunta": "Verifique o estoque do produto PRD-999",
  "resposta": "O produto `PRD-999` não foi encontrado na API de estoque (erro: `produto_nao_encontrado`). Portanto, não é possível verificar sua situação atual.",
  "passos": 2,
  "n8n": {
    "notificacao_enviada": false,
    "nivel_alerta": "NORMAL",
    "mensagem_alerta": "Analise registrada sem alerta critico (sem_produto)."
  }
}
```

---
## Cenário 3 — Pergunta conceitual (comportamento alternativo sem API)
- **Entrada:** `{"pergunta": "O que significa estoque baixo e quando devo repor um produto?"}`
- **Resultado esperado:** Responder diretamente a partir do conhecimento conceitual em 1 única execução do nó agente, sem realizar chamada desnecessária à API de estoque.
- **Execuções do nó agente:** `1`
- **Evidência técnica:** `evidencias/cenario3_pergunta_conceitual/resultado.json`
**Resultado observado:**

```json
{
  "pergunta": "O que significa estoque baixo e quando devo repor um produto?",
  "resposta": "O **estoque baixo** é uma situação que ocorre quando a quantidade atual de um produto no inventário é maior que zero, mas encontra-se abaixo do limite mínimo estipulado para a operação (ou seja: `0 < quantidade_atual < estoque_minimo`). Isso indica que o item está correndo sério risco de esgotamento e pode faltar para atender à demanda.\n\n### Quando você deve repor um produto?\n\nVocê deve iniciar o processo de reposição nas seguintes situações:\n\n1. **Quando o estoque estiver baixo**: Para evitar que o produto se esgote e gere ruptura nas vendas ou no atendimento.\n2. **Quando atingir o nível mínimo** (`quantidade_atual == estoque_minimo`): Este é o limite crítico de alerta. Qualquer nova saída fará com que o estoque entre na faixa de \"estoque baixo\" (ou esgotado), portanto, o pedido de reposição deve ser feito imediatamente ao atingir ou se aproximar deste patamar.\n3. **Quando o produto estiver esgotado** (`quantidade_atual == 0`): Situação em que a reposição é urgente, pois há falta completa do item.\n\n*Nota: Pergunta conceitual respondida diretamente, sem necessidade de consulta à ferramenta de estoque.*",
  "passos": 1,
  "n8n": {
    "notificacao_enviada": false,
    "nivel_alerta": "NORMAL",
    "mensagem_alerta": "Analise registrada sem alerta critico (sem_produto)."
  }
}
```

---
