"""Funções de filtragem do DataFrame de despesas."""

import pandas as pd


def filtrar_por_categoria(df: pd.DataFrame, categoria: str) -> pd.DataFrame:
    """Retorna apenas as despesas da categoria informada."""
    return df.loc[df["categoria"] == categoria].copy()


def filtrar_por_periodo(df: pd.DataFrame, data_inicio: str, data_fim: str) -> pd.DataFrame:
    """Retorna despesas dentro do intervalo de datas (formato AAAA-MM-DD)."""
    return df.loc[df["data"].between(data_inicio, data_fim)].copy()