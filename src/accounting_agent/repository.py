from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

CENTAVO = Decimal("0.01")


class ErroNegocioFerramenta(Exception):
    """Erro de regra de negócio que pode ser devolvido ao LLM como observação."""


class LedgerRepository:
    """Persistência SQLite local para lançamentos do desafio.

    A chave run_id é única: repetir uma chamada para a mesma execução não duplica
    o lançamento. Um run_id não pode ser reutilizado para dados diferentes.
    """

    def __init__(self, db_path: str | Path, chart_path: str | Path):
        self.db_path = Path(db_path)
        self.chart_path = Path(chart_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def load_chart(self) -> dict[str, dict[str, str]]:
        with self.chart_path.open("r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict) or not data:
            raise ValueError("Plano de contas vazio ou inválido.")
        return data

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=5)
        conn.row_factory = sqlite3.Row
        return conn

    def _initialize(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """CREATE TABLE IF NOT EXISTS lancamentos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    run_id TEXT NOT NULL UNIQUE,
                    operacao TEXT NOT NULL,
                    debito TEXT NOT NULL,
                    credito TEXT NOT NULL,
                    valor TEXT NOT NULL,
                    historico TEXT NOT NULL,
                    total_debitos TEXT NOT NULL,
                    total_creditos TEXT NOT NULL,
                    criado_em TEXT NOT NULL
                )"""
            )

    @staticmethod
    def money(value: Decimal | float | int | str) -> Decimal:
        try:
            dec = Decimal(str(value))
        except (InvalidOperation, ValueError) as exc:
            raise ErroNegocioFerramenta("valor monetário inválido.") from exc
        if not dec.is_finite() or dec <= 0:
            raise ErroNegocioFerramenta("o valor deve ser positivo e finito.")
        quantized = dec.quantize(CENTAVO)
        if quantized != dec:
            raise ErroNegocioFerramenta("o valor deve conter no máximo duas casas decimais.")
        return quantized

    def register(self, *, run_id: str, operation: str, debit: str, credit: str,
                 amount: Decimal | float, history: str) -> dict[str, Any]:
        chart = self.load_chart()
        if debit not in chart:
            raise ErroNegocioFerramenta(f"conta de débito inexistente: {debit}. Consulte o plano de contas.")
        if credit not in chart:
            raise ErroNegocioFerramenta(f"conta de crédito inexistente: {credit}. Consulte o plano de contas.")
        if debit == credit:
            raise ErroNegocioFerramenta("as contas de débito e crédito não podem ser iguais.")
        money = self.money(amount)
        if not history.strip():
            raise ErroNegocioFerramenta("o histórico do lançamento é obrigatório.")

        values = (run_id, operation, debit, credit, str(money), history.strip(),
                  str(money), str(money), datetime.now(timezone.utc).isoformat())
        with self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            existing = conn.execute("SELECT * FROM lancamentos WHERE run_id = ?", (run_id,)).fetchone()
            if existing:
                row = dict(existing)
                same = (row["debito"] == debit and row["credito"] == credit
                        and Decimal(row["valor"]) == money and row["historico"] == history.strip())
                if not same:
                    raise ErroNegocioFerramenta("idempotência: esta execução já registrou outro lançamento.")
                return row
            conn.execute(
                """INSERT INTO lancamentos
                (run_id, operacao, debito, credito, valor, historico, total_debitos, total_creditos, criado_em)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""", values)
            row = conn.execute("SELECT * FROM lancamentos WHERE run_id = ?", (run_id,)).fetchone()
            return dict(row)

    def get_by_run_id(self, run_id: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM lancamentos WHERE run_id = ?", (run_id,)).fetchone()
            return dict(row) if row else None

    def validate(self, run_id: str, expected_amount: Decimal | None = None) -> dict[str, Any]:
        row = self.get_by_run_id(run_id)
        if row is None:
            return {"valido": False, "motivo": "nenhum lançamento persistido para esta execução."}
        chart = self.load_chart()
        amount, debits, credits = Decimal(row["valor"]), Decimal(row["total_debitos"]), Decimal(row["total_creditos"])
        checks = {
            "conta_debito_existe": row["debito"] in chart,
            "conta_credito_existe": row["credito"] in chart,
            "valor_positivo": amount > 0,
            "partidas_dobradas": debits == credits,
            "valor_confere_com_operacao": expected_amount is None or amount == expected_amount,
        }
        return {"valido": all(checks.values()), "verificacoes": checks,
                "total_debitos": str(debits), "total_creditos": str(credits), "lancamento": row}
