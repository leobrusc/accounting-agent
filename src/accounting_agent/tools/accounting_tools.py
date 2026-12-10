from __future__ import annotations

import json
import unicodedata
from decimal import Decimal

from langchain_core.tools import tool

from ..repository import ErroNegocioFerramenta, LedgerRepository
from ..schemas import LancamentoArgs


def normalizar(texto: str) -> str:
    return unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode("ascii").lower().strip()


def criar_ferramentas(repository: LedgerRepository, *, run_id: str, operation: str,
                      expected_amount: Decimal | None) -> tuple[list, dict, set[str]]:
    """Cria ferramentas LangChain com estado por execução, sem expor esse estado ao LLM."""
    contas_consultadas: set[str] = set()

    @tool("consultar_plano_de_contas")
    def consultar_plano_de_contas(termo: str) -> str:
        """Consulta o plano de contas simplificado pelo nome ou parte do nome da conta.

        Args:
            termo: Termo de busca como 'aluguel' ou 'bancos'. A consulta é obrigatória antes do registro.
        """
        if len(termo.strip()) < 2:
            raise ErroNegocioFerramenta("informe um termo de busca com pelo menos dois caracteres.")
        chart = repository.load_chart()
        termo_norm = normalizar(termo)
        hits = [
            {"codigo": code, "conta": item["nome"], "grupo": item["grupo"]}
            for code, item in chart.items()
            if termo_norm in normalizar(item["nome"])
        ]
        if not hits:
            raise ErroNegocioFerramenta(f"nenhuma conta encontrada para '{termo}'. Tente outro termo.")
        contas_consultadas.update(item["codigo"] for item in hits)
        return json.dumps({"termo": termo, "contas": hits}, ensure_ascii=False)

    @tool(args_schema=LancamentoArgs)
    def registrar_lancamento(debito: str, credito: str, valor: float, historico: str) -> str:
        """Registra um único lançamento contábil em partidas dobradas.

        Use somente depois de consultar o plano de contas e obter os dois códigos.
        O código valida as contas, o valor da operação, a duplicidade e o equilíbrio.
        """
        if debito not in contas_consultadas or credito not in contas_consultadas:
            faltantes = [code for code in (debito, credito) if code not in contas_consultadas]
            raise ErroNegocioFerramenta(
                "os códigos precisam ser obtidos pela ferramenta consultar_plano_de_contas antes do registro; "
                f"consultas pendentes para: {', '.join(faltantes)}."
            )
        amount = repository.money(valor)
        if expected_amount is not None and amount != expected_amount:
            raise ErroNegocioFerramenta(
                f"valor proposto ({amount}) diverge do valor explícito na operação ({expected_amount}). Não registre."
            )
        row = repository.register(
            run_id=run_id, operation=operation, debit=debito, credit=credito,
            amount=amount, history=historico,
        )
        return json.dumps({
            "status": "registrado", "id": row["id"], "debito": row["debito"],
            "credito": row["credito"], "valor": row["valor"], "historico": row["historico"],
            "total_debitos": row["total_debitos"], "total_creditos": row["total_creditos"],
        }, ensure_ascii=False)

    tools = [consultar_plano_de_contas, registrar_lancamento]
    return tools, {t.name: t for t in tools}, contas_consultadas
