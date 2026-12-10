from decimal import Decimal
from pathlib import Path

import pytest

from accounting_agent.repository import ErroNegocioFerramenta, LedgerRepository
from accounting_agent.money import extrair_valor_brl

ROOT = Path(__file__).resolve().parents[1]
CHART = ROOT / "data" / "plano_de_contas.json"


def test_operacao_a_valor_brl():
    assert extrair_valor_brl("Aluguel de R$ 2.500,00 por transferência") == Decimal("2500.00")


def test_lancamento_balanced_and_validated(tmp_path):
    repo = LedgerRepository(tmp_path / "ledger.db", CHART)
    row = repo.register(run_id="run-1", operation="aluguel", debit="4.1.2", credit="1.1.2",
                        amount=Decimal("2500.00"), history="Aluguel do escritório - novembro/2026")
    validation = repo.validate("run-1", Decimal("2500.00"))
    assert row["debito"] == "4.1.2"
    assert row["credito"] == "1.1.2"
    assert validation["valido"] is True
    assert validation["verificacoes"]["partidas_dobradas"] is True


def test_reject_unknown_account(tmp_path):
    repo = LedgerRepository(tmp_path / "ledger.db", CHART)
    with pytest.raises(ErroNegocioFerramenta, match="inexistente"):
        repo.register(run_id="run-2", operation="aluguel", debit="9.9.9", credit="1.1.2",
                      amount=Decimal("2500.00"), history="Aluguel")


def test_idempotency_does_not_duplicate(tmp_path):
    repo = LedgerRepository(tmp_path / "ledger.db", CHART)
    kwargs = dict(run_id="run-3", operation="aluguel", debit="4.1.2", credit="1.1.2",
                  amount=Decimal("2500.00"), history="Aluguel novembro")
    first = repo.register(**kwargs)
    second = repo.register(**kwargs)
    assert first["id"] == second["id"]


def test_idempotency_rejects_different_payload(tmp_path):
    repo = LedgerRepository(tmp_path / "ledger.db", CHART)
    repo.register(run_id="run-4", operation="aluguel", debit="4.1.2", credit="1.1.2",
                  amount=Decimal("2500.00"), history="Aluguel novembro")
    with pytest.raises(ErroNegocioFerramenta, match="idempotência"):
        repo.register(run_id="run-4", operation="aluguel", debit="4.1.2", credit="1.1.2",
                      amount=Decimal("3000.00"), history="Aluguel novembro")


def test_reject_amount_mismatch_at_validation(tmp_path):
    repo = LedgerRepository(tmp_path / "ledger.db", CHART)
    repo.register(run_id="run-5", operation="aluguel", debit="4.1.2", credit="1.1.2",
                  amount=Decimal("2500.00"), history="Aluguel novembro")
    assert repo.validate("run-5", Decimal("2501.00"))["valido"] is False
