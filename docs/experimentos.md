# Experimentos do AccountingAgent 0.4

Este documento registra experimentos executados com o LLM real NVIDIA Nemotron 3.5 Lightning via OpenRouter. Os resultados abaixo distinguem chamadas reais ao modelo de testes locais determinísticos.

## Resultados

| ID | Hipótese | Procedimento | Resultado observado | Estado |
|---|---|---|---|---|
| E1 — Planning | O LLM gera um plano explícito, ordenado e validado antes de qualquer ferramenta ser chamada. | Chamada real a `gerar_plano`, com saída estruturada via function calling e validação Pydantic. | Plano com quatro etapas, ordem crescente, objetivos, justificativas, critério de conclusão e riscos/controles. | Aprovado |
| E2 — Function calling e seleção de ferramentas | O modelo seleciona ferramentas e argumentos a partir da operação, e observa os retornos para concluir o fluxo. | Teste de diagnóstico de ferramenta; consultas reais a `consultar_plano_de_contas`; execução integral do agente. | O agente consultou `aluguel` e `bancos`, registrou o lançamento e, na quarta iteração, recebeu a observação do registro e respondeu ao usuário. | Aprovado |
| E3 — Persistência e validação determinística | O código valida as regras contábeis e impede conclusão sem registro persistido. | Registro em SQLite e execução de `LedgerRepository.validate`; testes unitários locais. | As cinco verificações retornaram `true`: contas existentes, valor positivo, partidas dobradas e valor conforme a operação. Seis testes unitários locais haviam sido aprovados. | Aprovado no cenário positivo; testes de recuperação de erros reais do LLM ainda pendentes |

## Execução real — Operação A

- Data: 10/12/2026.
- Modelo: `nvidia/nemotron-3.5-lightning:free`.
- Provedor: OpenRouter.
- `run_id`: `41f77f8b-e79a-4373-af97-befdf8c05b44`.
- Status: `concluido`.
- Iterações do agent loop: 4.
- Débito: `4.1.2` — Despesa com aluguel — R$ 2.500,00.
- Crédito: `1.1.2` — Bancos conta movimento — R$ 2.500,00.
- Total de débitos: R$ 2.500,00.
- Total de créditos: R$ 2.500,00.
- Eventos: `plan.generated`, duas consultas `consultar_plano_de_contas`, `registrar_lancamento`, `ledger.validation`, `agent.awaiting_observation` e `run.completed`.
- Persistência: arquivo SQLite gerado no ambiente Colab em `artifacts/accounting_ledger_react.sqlite3`.
- Log: `reports/evidencias/execucao_operacao_A_react.jsonl`.

## Limitações e interpretação

A execução comprova o workflow agentic e a gravação do lançamento no SQLite local. Ela não executa uma transferência bancária real, não consulta extrato ou comprovante e não integra com ERP. O arquivo SQLite foi armazenado no ambiente de execução do Colab; o artefato JSONL é a evidência versionada neste repositório.

Os cenários de falha de API, recuperação de erro pelo LLM e indisponibilidade do provedor devem ser avaliados em experimentos adicionais. O resultado positivo da Operação A não deve ser interpretado como cobertura completa de todos os cenários de erro.
