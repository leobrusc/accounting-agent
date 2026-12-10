from __future__ import annotations

import re
from decimal import Decimal

BRL_PATTERN = re.compile(r"R\$\s*([0-9]{1,3}(?:\.[0-9]{3})*,[0-9]{2}|[0-9]+,[0-9]{2})", re.IGNORECASE)


def extrair_valor_brl(texto: str) -> Decimal | None:
    """Extrai valor explícito com R$; falha em caso de ambiguidade."""
    encontrados = BRL_PATTERN.findall(texto)
    if not encontrados:
        return None
    if len(encontrados) > 1:
        raise ValueError("A operação contém mais de um valor em reais; informe uma única operação por execução.")
    return Decimal(encontrados[0].replace(".", "").replace(",", ".")).quantize(Decimal("0.01"))
