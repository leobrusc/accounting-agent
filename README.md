# AccountingAgent 0.4

Primeiro workflow agentic completo do projeto integrador do curso **Engenharia de Agentes em Produção — I2A2 Brasil**.

## Operação obrigatória A

Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.

Resultado esperado: débito em **4.1.2 — Despesa com aluguel** e crédito em **1.1.2 — Bancos conta movimento**, por R$ 2.500,00.

## Arquitetura

- Planejamento explícito antes da execução, com Pydantic e structured output via function calling; o plano é limitado às ferramentas e capacidades realmente disponíveis.
- Agent loop ReAct com limite de iterações, retorno das ferramentas como observação ao LLM e critérios de parada.
- Function calling com ferramentas para consultar o plano de contas e registrar lançamentos.
- Persistência local SQLite.
- Validação determinística de contas válidas e partidas dobradas.
- Logging estruturado para auditoria e evidência de execução.
- LLM por LangChain e OpenRouter. Modelo padrão testado: `nvidia/nemotron-3.5-lightning:free`.

## Estrutura

```text
.
├── data/
├── docs/
├── notebooks/
├── reports/
├── src/accounting_agent/
│   ├── agents/
│   ├── llm/
│   ├── skills/
│   ├── tools/
│   ├── agent.py
│   ├── cli.py
│   ├── config.py
│   ├── money.py
│   ├── repository.py
│   └── schemas.py
└── tests/
```

## Execução local

Python 3.10+.

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -e ".[dev]"
cp .env.example .env
# Configure OPENROUTER_API_KEY em .env
python -m accounting_agent.cli --operation "Paguei o aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária."
pytest -q
```

## Google Colab

Abra `notebooks/AccountingAgent_0_4_Colab.ipynb`, adicione `OPENROUTER_API_KEY` em Secrets e habilite o acesso do notebook. O modelo padrão é `nvidia/nemotron-3.5-lightning:free`, já utilizado em teste real de conectividade. Structured output usa explicitamente `function_calling` e validação Pydantic; não depende do parâmetro `response_format`, não anunciado no endpoint gratuito. O function calling do agente ainda deve ser testado no ambiente de execução antes de considerar a evidência finalizada.

## Testes locais

```bash
pytest -q
```

Os testes locais validam extração monetária, persistência SQLite, contas válidas, idempotência e equilíbrio contábil. Eles não substituem a execução com LLM real exigida pelo desafio.

## Segurança

Nunca versione `.env`, chaves de API ou bancos SQLite locais. Use `.env.example` como modelo e os Secrets do Colab ou variáveis de ambiente no Cloud Shell. Não coloque sua chave no notebook nem em capturas de tela.

## Relatório e evidência da execução real

- Relatório LaTeX: `reports/relatorio_accountingagent_0_4.tex`.
- Log JSON Lines da execução real aprovada: `reports/evidencias/execucao_operacao_A_react.jsonl`.
- Experimentos e resultados medidos: `docs/experimentos.md`.
- Notebook reprodutível: `notebooks/AccountingAgent_0_4_Colab.ipynb`.

Execução registrada em 10/12/2026 com `nvidia/nemotron-3.5-lightning:free`: quatro iterações, duas consultas ao plano de contas, um registro SQLite, observação do retorno pelo LLM e cinco verificações determinísticas aprovadas. A execução não realiza transferência bancária real nem integra com ERP.

## Licença

MIT.
