# Experimentos do AccountingAgent 0.4

Este documento registra experimentos reproduzíveis do projeto. Os três experimentos abaixo foram definidos a partir dos tópicos das Aulas 2 e 3. **Preencher resultados medidos somente após executar com LLM real**; testes offline não devem ser apresentados como chamadas reais ao modelo.

| ID | Hipótese | Procedimento | Métrica/critério | Estado |
|---|---|---|---|---|
| E1 — Planning | O LLM gera um plano ordenado que inclui consulta ao plano, registro e validação antes de qualquer tool call. | Executar a operação A e inspecionar `plan.generated` no log. | Plano presente, ordenação única e etapas obrigatórias. | Preparado; execução real pendente. |
| E2 — Tool selection | O modelo escolhe `consultar_plano_de_contas` para localizar as contas e `registrar_lancamento` somente depois das consultas. | Executar a operação A e verificar `tool.call` / `tool.result`. | Duas contas obtidas por ferramenta antes do registro. | Preparado; execução real pendente. |
| E3 — Error handling | Erros de schema/regra são devolvidos como observações e não provocam sucesso falso. | Exercitar conta inexistente, valor divergente, chamada inválida e finalização prematura. | Mensagem de erro acionável; sem linha contábil inválida; parada por limite definido. | Testes determinísticos locais disponíveis; execução LLM real pendente. |

## Registro de execução real

- Data/hora:
- Modelo:
- `run_id`:
- Resultado:
- Número de iterações:
- Observações:
- Log: `reports/evidencias/execucao_operacao_A.jsonl`
