"""Cálculo de métricas descritivas e resumos agregados."""

import pandas as pd


def calcular_metricas(df: pd.DataFrame) -> dict:
    """Retorna as principais métricas financeiras do período."""
    idx_maior: int = df["valor_abs"].idxmax()
    idx_menor: int = df["valor_abs"].idxmin()

    return {
        "total_gasto":   df["valor_abs"].sum(),
        "media_diaria":  df.groupby("data")["valor_abs"].sum().mean(),
        "media_mensal":  df.groupby("mes")["valor_abs"].sum().mean(),
        "n_transacoes":  len(df),
        "por_categoria": df.groupby("categoria")["valor_abs"].sum().sort_values(ascending=False),
        "por_mes":       df.groupby("mes")["valor_abs"].sum().sort_index(),
        "maior_despesa": {"descricao": df.at[idx_maior, "descricao"], "valor": df.at[idx_maior, "valor_abs"]},
        "menor_despesa": {"descricao": df.at[idx_menor, "descricao"], "valor": df.at[idx_menor, "valor_abs"]},
    }


def resumo_por_categoria(df: pd.DataFrame) -> pd.DataFrame:
    """Retorna total, percentual, média e contagem agrupados por categoria."""
    resumo: pd.DataFrame = (
        df.groupby("categoria")["valor_abs"]
        .agg(total="sum", transacoes="count", media="mean")
        .sort_values("total", ascending=False)
    )
    resumo["percentual"] = (resumo["total"] / resumo["total"].sum() * 100).round(2)
    return resumo


def resumo_mensal(df: pd.DataFrame) -> pd.DataFrame:
    """Retorna total por mês e variação percentual mês a mês."""
    mensal: pd.DataFrame = (
        df.groupby("mes")["valor_abs"]
        .sum()
        .reset_index(name="total")
    )
    mensal["variacao_pct"] = mensal["total"].pct_change() * 100
    return mensal