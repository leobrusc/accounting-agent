from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class EtapaPlano(BaseModel):
    """Etapa ordenada de um plano operacional gerado pelo LLM."""

    model_config = ConfigDict(extra="forbid")
    ordem: int = Field(ge=1, description="Posição da etapa no plano.")
    acao: str = Field(
        min_length=3,
        max_length=160,
        description="Ação objetiva e concisa a executar; pode incluir contexto operacional necessário.",
    )
    objetivo: str = Field(min_length=8, max_length=300, description="Objetivo verificável da etapa.")
    justificativa: str = Field(min_length=8, max_length=300, description="Por que a etapa vem nesta posição.")


class PlanoExecucao(BaseModel):
    """Plano explícito produzido antes de qualquer chamada de ferramenta."""

    model_config = ConfigDict(extra="forbid")
    resumo_operacao: str = Field(min_length=10, max_length=500)
    etapas: list[EtapaPlano] = Field(min_length=3, max_length=7)
    criterio_de_conclusao: str = Field(min_length=10, max_length=300)
    riscos_e_controles: list[str] = Field(min_length=1, max_length=5)


class LancamentoArgs(BaseModel):
    """Argumentos validados do registro contábil em partidas dobradas."""

    model_config = ConfigDict(extra="forbid")
    debito: str = Field(pattern=r"^\d+\.\d+\.\d+$", description="Código da conta debitada, obtido na consulta ao plano de contas.")
    credito: str = Field(pattern=r"^\d+\.\d+\.\d+$", description="Código da conta creditada, obtido na consulta ao plano de contas.")
    valor: float = Field(gt=0, description="Valor da operação em reais, positivo e com no máximo duas casas decimais.")
    historico: str = Field(min_length=8, max_length=250, description="Histórico objetivo do lançamento.")
