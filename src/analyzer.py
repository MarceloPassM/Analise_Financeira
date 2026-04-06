"""
analyzer.py
===========
Geração de métricas descritivas (RF04) e insights automáticos (RF06).
Também oferece funções de filtragem de dados (RF08).
"""

import pandas as pd
import numpy as np


def calcular_metricas(df: pd.DataFrame) -> dict:
    """
    Calcula as principais métricas financeiras do período.

    Parâmetros
    ----------
    df : pd.DataFrame
        DataFrame de despesas já tratado pelo loader.

    Retorna
    -------
    dict com as chaves:
        - total_gasto    : float
        - media_diaria   : float
        - media_mensal   : float
        - n_transacoes   : int
        - maior_despesa  : dict {descricao, valor}
        - menor_despesa  : dict {descricao, valor}
        - por_categoria  : pd.Series (categoria → total)
        - por_mes        : pd.Series (mes → total)
    """
    total_gasto   = df["valor_abs"].sum()
    media_diaria  = df.groupby("data")["valor_abs"].sum().mean()
    media_mensal  = df.groupby("mes")["valor_abs"].sum().mean()
    n_transacoes  = len(df)
    por_categoria = df.groupby("categoria")["valor_abs"].sum().sort_values(ascending=False)
    por_mes       = df.groupby("mes")["valor_abs"].sum().sort_index()

    idx_maior = df["valor_abs"].idxmax()
    idx_menor = df["valor_abs"].idxmin()

    return {
        "total_gasto":   total_gasto,
        "media_diaria":  media_diaria,
        "media_mensal":  media_mensal,
        "n_transacoes":  n_transacoes,
        "por_categoria": por_categoria,
        "por_mes":       por_mes,
        "maior_despesa": {
            "descricao": df.loc[idx_maior, "descricao"],
            "valor":     df.loc[idx_maior, "valor_abs"],
        },
        "menor_despesa": {
            "descricao": df.loc[idx_menor, "descricao"],
            "valor":     df.loc[idx_menor, "valor_abs"],
        },
    }


def resumo_por_categoria(df: pd.DataFrame) -> pd.DataFrame:
    """
    Gera um DataFrame com total, percentual, média e contagem por categoria.

    Parâmetros
    ----------
    df : pd.DataFrame

    Retorna
    -------
    pd.DataFrame com colunas: total, percentual, transacoes, media
    """
    total_geral = df["valor_abs"].sum()

    resumo = (
        df.groupby("categoria")["valor_abs"]
        .agg(total="sum", transacoes="count", media="mean")
        .sort_values("total", ascending=False)
    )
    resumo["percentual"] = (resumo["total"] / total_geral * 100).round(2)
    return resumo


def resumo_mensal(df: pd.DataFrame) -> pd.DataFrame:
    """
    Gera evolução mensal com variação percentual mês a mês.

    Parâmetros
    ----------
    df : pd.DataFrame

    Retorna
    -------
    pd.DataFrame com colunas: mes, total, variacao_pct
    """
    mensal = df.groupby("mes")["valor_abs"].sum().reset_index()
    mensal.columns = ["mes", "total"]
    mensal["variacao_pct"] = mensal["total"].pct_change() * 100
    return mensal


def gerar_insights(df: pd.DataFrame) -> list[dict]:
    """
    Analisa os dados e retorna uma lista de insights automáticos (RF06).

    Cada insight é um dict com:
        - tipo    : str  ('alerta', 'atencao', 'positivo')
        - titulo  : str
        - texto   : str

    Parâmetros
    ----------
    df : pd.DataFrame

    Retorna
    -------
    list[dict]
    """
    metricas      = calcular_metricas(df)
    por_categoria = metricas["por_categoria"]
    por_mes       = metricas["por_mes"]
    total         = metricas["total_gasto"]
    insights      = []

    top_cat = por_categoria.index[0]
    top_pct = (por_categoria.iloc[0] / total) * 100
    insights.append({
        "tipo":   "alerta",
        "titulo": "Concentração de gastos",
        "texto":  (
            f"{top_pct:.1f}% do total está em '{top_cat}' "
            f"(R$ {por_categoria.iloc[0]:,.2f}). "
            "Possível oportunidade de redução."
        ),
    })

    if len(por_mes) >= 2:
        ultimo  = por_mes.iloc[-1]
        penult  = por_mes.iloc[-2]
        variacao = ((ultimo - penult) / penult) * 100
        if variacao > 5:
            tipo  = "alerta"
            texto = f"Gastos aumentaram {variacao:+.1f}% entre {por_mes.index[-2]} e {por_mes.index[-1]}."
        elif variacao < -5:
            tipo  = "positivo"
            texto = f"Gastos reduziram {variacao:+.1f}% entre {por_mes.index[-2]} e {por_mes.index[-1]}."
        else:
            tipo  = "atencao"
            texto = f"Gastos estáveis entre os últimos dois meses (variação de {variacao:+.1f}%)."
        insights.append({"tipo": tipo, "titulo": "Tendência mensal", "texto": texto})

    if len(por_categoria) > 1:
        seg_cat = por_categoria.index[1]
        seg_pct = (por_categoria.iloc[1] / total) * 100
        insights.append({
            "tipo":   "atencao",
            "titulo": "Segunda maior categoria",
            "texto":  (
                f"'{seg_cat}' representa {seg_pct:.1f}% dos gastos "
                f"(R$ {por_categoria.iloc[1]:,.2f})."
            ),
        })

    insights.append({
        "tipo":   "positivo",
        "titulo": "Comportamento geral",
        "texto":  (
            f"{metricas['n_transacoes']} transações registradas. "
            f"Gasto médio diário: R$ {metricas['media_diaria']:,.2f}. "
            f"Maior despesa: R$ {metricas['maior_despesa']['valor']:,.2f} "
            f"({metricas['maior_despesa']['descricao']})."
        ),
    })

    std  = df["valor_abs"].std()
    mean = df["valor_abs"].mean()
    cv   = (std / mean) * 100  # coeficiente de variação
    if cv > 80:
        insights.append({
            "tipo":   "atencao",
            "titulo": "Alta variabilidade nos gastos",
            "texto":  (
                f"O desvio padrão dos valores é R$ {std:,.2f} "
                f"(coeficiente de variação: {cv:.0f}%). "
                "Seus gastos são muito irregulares — considere um orçamento fixo por categoria."
            ),
        })

    return insights


def filtrar_por_categoria(df: pd.DataFrame, categoria: str) -> pd.DataFrame:
    """
    Filtra o DataFrame por uma categoria específica (RF08).

    Parâmetros
    ----------
    df : pd.DataFrame
    categoria : str
        Nome exato da categoria (ex: 'Alimentação').

    Retorna
    -------
    pd.DataFrame filtrado.
    """
    return df[df["categoria"] == categoria].copy()


def filtrar_por_periodo(df: pd.DataFrame, data_inicio: str, data_fim: str) -> pd.DataFrame:
    """
    Filtra o DataFrame por intervalo de datas (RF08).

    Parâmetros
    ----------
    df : pd.DataFrame
    data_inicio : str  (formato 'AAAA-MM-DD')
    data_fim    : str  (formato 'AAAA-MM-DD')

    Retorna
    -------
    pd.DataFrame filtrado.
    """
    mask = (df["data"] >= data_inicio) & (df["data"] <= data_fim)
    return df[mask].copy()