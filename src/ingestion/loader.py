"""Importação, validação e enriquecimento do CSV de despesas."""

import pandas as pd
from src.ingestion.categories import categorize

REQUIRED_COLS: frozenset[str] = frozenset({"data", "descricao", "valor"})


def load_and_clean(filepath: str) -> pd.DataFrame:
    """Lê o CSV, valida, limpa e retorna DataFrame enriquecido com colunas derivadas."""
    df: pd.DataFrame = _ler_csv(filepath)
    df = _limpar(df)
    return _enriquecer(df)


def _ler_csv(filepath: str) -> pd.DataFrame:
    """Lê o arquivo CSV e lança erro descritivo se não encontrado."""
    try:
        return pd.read_csv(filepath)
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Arquivo não encontrado: '{filepath}'\n"
            "Uso: python main.py data/exemplo_gastos.csv"
        )


def _limpar(df: pd.DataFrame) -> pd.DataFrame:
    """Padroniza, valida, converte tipos e filtra apenas despesas (valor < 0)."""
    df.columns = df.columns.str.strip().str.lower()

    if missing := REQUIRED_COLS - set(df.columns):
        raise ValueError(f"Colunas ausentes no CSV: {missing}")

    df = df.dropna(subset=list(REQUIRED_COLS))
    df["data"]  = pd.to_datetime(df["data"],  errors="coerce")
    df["valor"] = pd.to_numeric(df["valor"],  errors="coerce")
    df = df.dropna(subset=["data", "valor"])
    df = df.loc[df["valor"] < 0].reset_index(drop=True)

    if df.empty:
        raise ValueError(
            "Nenhuma despesa encontrada. "
            "Verifique se os valores estão negativos (ex: -150.00)."
        )
    return df


def _enriquecer(df: pd.DataFrame) -> pd.DataFrame:
    """Adiciona colunas derivadas necessárias para análise."""
    df = df.copy()
    df["categoria"]  = df["descricao"].map(categorize)
    df["valor_abs"]  = df["valor"].abs()
    df["mes"]        = df["data"].dt.to_period("M").astype(str)
    df["dia_semana"] = df["data"].dt.day_name()
    return df