"""Geração de insights automáticos a partir das métricas calculadas."""

import pandas as pd
from src.analysis.metrics import calcular_metricas


def gerar_insights(df: pd.DataFrame) -> list[dict]:
    """Retorna lista de insights com tipo, titulo e texto baseados nos dados."""
    metricas      = calcular_metricas(df)
    por_categoria = metricas["por_categoria"]
    por_mes       = metricas["por_mes"]
    total: float  = metricas["total_gasto"]

    return [ins for ins in [
        _insight_categoria_dominante(por_categoria, total),
        _insight_tendencia_mensal(por_mes),
        _insight_segunda_categoria(por_categoria, total) if len(por_categoria) > 1 else None,
        _insight_comportamento_geral(metricas),
        _insight_variabilidade(df),
    ] if ins is not None]


def _insight_categoria_dominante(por_categoria: pd.Series, total: float) -> dict:
    """Retorna insight sobre a categoria com maior concentração de gastos."""
    top_cat: str   = por_categoria.index[0]
    top_pct: float = por_categoria.iloc[0] / total * 100
    return {
        "tipo":   "alerta",
        "titulo": "Concentracao de gastos",
        "texto":  f"{top_pct:.1f}% do total em '{top_cat}' (R$ {por_categoria.iloc[0]:,.2f}). Possivel reducao.",
    }


def _insight_tendencia_mensal(por_mes: pd.Series) -> dict | None:
    """Retorna insight sobre variação entre os dois últimos meses, ou None se insuficiente."""
    if len(por_mes) < 2:
        return None
    variacao: float = (por_mes.iloc[-1] - por_mes.iloc[-2]) / por_mes.iloc[-2] * 100
    tipo  = "alerta"   if variacao >  5 else "positivo" if variacao < -5 else "atencao"
    texto = (
        f"Gastos aumentaram {variacao:+.1f}% entre {por_mes.index[-2]} e {por_mes.index[-1]}." if variacao > 5
        else f"Gastos reduziram {variacao:+.1f}% entre {por_mes.index[-2]} e {por_mes.index[-1]}." if variacao < -5
        else f"Gastos estaveis nos ultimos dois meses (variacao de {variacao:+.1f}%)."
    )
    return {"tipo": tipo, "titulo": "Tendencia mensal", "texto": texto}


def _insight_segunda_categoria(por_categoria: pd.Series, total: float) -> dict:
    """Retorna insight sobre a segunda maior categoria de gastos."""
    seg_cat: str   = por_categoria.index[1]
    seg_pct: float = por_categoria.iloc[1] / total * 100
    return {
        "tipo":   "atencao",
        "titulo": "Segunda maior categoria",
        "texto":  f"'{seg_cat}' representa {seg_pct:.1f}% dos gastos (R$ {por_categoria.iloc[1]:,.2f}).",
    }


def _insight_comportamento_geral(metricas: dict) -> dict:
    """Retorna resumo geral do comportamento de gastos no período."""
    return {
        "tipo":   "positivo",
        "titulo": "Comportamento geral",
        "texto":  (
            f"{metricas['n_transacoes']} transacoes. "
            f"Media diaria: R$ {metricas['media_diaria']:,.2f}. "
            f"Maior despesa: R$ {metricas['maior_despesa']['valor']:,.2f} "
            f"({metricas['maior_despesa']['descricao']})."
        ),
    }


def _insight_variabilidade(df: pd.DataFrame) -> dict | None:
    """Retorna insight sobre alta variabilidade nos valores, ou None se não aplicável."""
    std: float  = df["valor_abs"].std()
    cv: float   = std / df["valor_abs"].mean() * 100
    if cv <= 80:
        return None
    return {
        "tipo":   "atencao",
        "titulo": "Alta variabilidade",
        "texto":  f"Desvio padrao R$ {std:,.2f} (CV: {cv:.0f}%). Considere orcamento fixo por categoria.",
    }