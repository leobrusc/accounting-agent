from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_MODEL = "nvidia/nemotron-3.5-lightning:free"
DEFAULT_CHART_PATH = PROJECT_ROOT / "data" / "plano_de_contas.json"
DEFAULT_DB_PATH = PROJECT_ROOT / "artifacts" / "accounting_ledger.sqlite3"
DEFAULT_LOG_PATH = PROJECT_ROOT / "reports" / "evidencias" / "execucao_operacao_A.jsonl"
MAX_ITERATIONS = 6
MAX_CONSECUTIVE_ERRORS = 2
MAX_TOOL_RETRIES = 2
