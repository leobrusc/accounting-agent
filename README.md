# AccountingAgent 0.4

Primeiro workflow agentic completo do projeto integrador do curso **Engenharia de Agentes em Produção — I2A2 Brasil**.

## Operação obrigatória A

Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária.

Resultado esperado: débito em **4.1.2 — Despesa com aluguel** e crédito em **1.1.2 — Bancos conta movimento**, por R$ 2.500,00.

## Arquitetura

- Planejamento explícito antes da execução.
- Agent loop com limite de iterações e critérios de parada.
- Function calling com ferramentas para consultar o plano de contas e registrar lançamentos.
- Persistência local SQLite.
- Validação determinística de contas válidas e partidas dobradas.
- Logging estruturado para auditoria e evidência de execução.
- Integração de LLM por LangChain e OpenRouter, com modelo padrão `openrouter/free`.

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

Abra `notebooks/AccountingAgent_0_4_Colab.ipynb`, adicione `OPENROUTER_API_KEY` em Secrets e habilite o acesso do notebook. O padrão é `openrouter/free`; a execução exige que exista ao menos um modelo gratuito compatível com tool calling e saída estruturada disponível no roteador.

## Testes locais

```bash
pytest -q
```

Os testes locais validam extração monetária, persistência SQLite, contas válidas, idempotência e equilíbrio contábil. Eles não substituem a execução com LLM real exigida pelo desafio.

## Segurança

Nunca versione `.env`, chaves de API ou bancos SQLite locais. Use `.env.example` como modelo e os Secrets do Colab ou variáveis de ambiente no Cloud Shell. Não coloque sua chave no notebook nem em capturas de tela.

## Relatório

O relatório em LaTeX está em `reports/relatorio_accountingagent_0_4.tex`. A execução real deve ser anexada em `reports/evidencias/`; não são aceitos logs simulados.

## Licença

MIT.
