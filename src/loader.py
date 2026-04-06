"""
loader.py
=========
Responsável por importar e limpar o CSV de despesas (RF01 e RF02).

Pipeline de limpeza:
    1. Leitura do CSV com pandas
    2. Padronização dos nomes de colunas
    3. Remoção de linhas com valores nulos
    4. Conversão de tipos (data e valor numérico)
    5. Filtro: apenas despesas (valor < 0)
    6. Criação de colunas derivadas para análise
"""

import pandas as pd
from src.categories import categorize


def load_and_clean(filepath: str) -> pd.DataFrame:
    """
    Importa e trata o arquivo CSV de despesas.

    Parâmetros
    ----------
    filepath : str
        Caminho para o arquivo CSV.
        Formato esperado: data, descricao, valor

    Retorna
    -------
    pd.DataFrame
        DataFrame limpo e enriquecido com as colunas:
        - data        : datetime
        - descricao   : str
        - valor       : float (negativo)
        - valor_abs   : float (positivo)
        - categoria   : str
        - mes         : str  (ex: '2025-01')
        - dia_semana  : str  (ex: 'Monday')

    Raises
    ------
    FileNotFoundError
        Se o arquivo não for encontrado no caminho informado.
    ValueError
        Se o arquivo não contiver despesas válidas após a limpeza.
    """
    try:
        df = pd.read_csv(filepath)
    except FileNotFoundError:
        raise FileNotFoundError(
            f"Arquivo não encontrado: '{filepath}'\n"
            "Verifique o caminho ou use: python main.py data/exemplo_gastos.csv"
        )

    df.columns = df.columns.str.strip().str.lower()

    colunas_obrigatorias = {"data", "descricao", "valor"}
    if not colunas_obrigatorias.issubset(df.columns):
        faltando = colunas_obrigatorias - set(df.columns)
        raise ValueError(f"Colunas ausentes no CSV: {faltando}")

    df = df.dropna(subset=["data", "descricao", "valor"])
    df["data"]  = pd.to_datetime(df["data"], errors="coerce")
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    df = df.dropna(subset=["data", "valor"])

    df = df[df["valor"] < 0].copy()
    df = df.reset_index(drop=True)

    if df.empty:
        raise ValueError(
            "Nenhuma despesa encontrada no arquivo.\n"
            "Certifique-se de que os valores das despesas são negativos (ex: -150.00)."
        )

    df["categoria"] = df["descricao"].apply(categorize)

    df["valor_abs"]  = df["valor"].abs()
    df["mes"]        = df["data"].dt.to_period("M").astype(str)
    df["dia_semana"] = df["data"].dt.day_name()

    return df