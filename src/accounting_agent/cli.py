from __future__ import annotations

import argparse
import json
import os

from .agents.accounting_agent import AccountingAgent

DEFAULT_OPERATION = "Pagamento do aluguel do escritório referente a novembro de 2026, no valor de R$ 2.500,00, por transferência bancária."


def main() -> int:
    parser = argparse.ArgumentParser(description="Executa o AccountingAgent 0.4 com LLM real e ferramentas LangChain.")
    parser.add_argument("--operation", default=DEFAULT_OPERATION, help="Operação contábil em texto livre.")
    parser.add_argument("--model", default=os.getenv("OPENROUTER_MODEL", "nvidia/nemotron-3.5-lightning:free"))
    parser.add_argument("--db", default="artifacts/accounting_ledger.sqlite3")
    parser.add_argument("--log", default="reports/evidencias/execucao_operacao_A.jsonl")
    parser.add_argument("--max-iterations", type=int, default=6)
    args = parser.parse_args()

    agent = AccountingAgent(model_name=args.model, db_path=args.db, log_path=args.log,
                            max_iterations=args.max_iterations)
    result = agent.run(args.operation)
    print("\n=== RESULTADO FINAL ===")
    print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
    return 0 if result["status"] == "concluido" else 2


if __name__ == "__main__":
    raise SystemExit(main())
