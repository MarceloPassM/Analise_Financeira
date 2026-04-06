"""
exporter.py
===========
Exportação dos resultados da análise para arquivos CSV (RF09).

Arquivos gerados em outputs/:
    - gastos_tratados.csv     : dataset completo tratado e categorizado
    - resumo_categorias.csv   : total, percentual e média por categoria
    - evolucao_mensal.csv     : total e variação mês a mês
"""

import os
import pandas as pd

OUTPUT_DIR = "outputs"


def exportar_resultados(
    df: pd.DataFrame,
    resumo_cat: pd.DataFrame,
    evolucao_mensal: pd.DataFrame,
) -> None:
    """
    Exporta os principais resultados da análise como arquivos CSV.

    Parâmetros
    ----------
    df              : pd.DataFrame  — dataset tratado e categorizado
    resumo_cat      : pd.DataFrame  — resumo por categoria
    evolucao_mensal : pd.DataFrame  — evolução mensal com variação
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # gastos_tratados.csv
    df_export = df[["data", "descricao", "categoria", "valor_abs", "mes"]].copy()
    df_export.columns = ["data", "descricao", "categoria", "valor", "mes"]
    df_export["data"]  = df_export["data"].dt.strftime("%d/%m/%Y")
    df_export["valor"] = df_export["valor"].round(2)
    _salvar_csv(df_export, "gastos_tratados.csv", index=False)

    # resumo_categorias.csv
    resumo = resumo_cat.copy()
    resumo["total"]       = resumo["total"].round(2)
    resumo["media"]       = resumo["media"].round(2)
    resumo["percentual"]  = resumo["percentual"].round(2).astype(str) + "%"
    _salvar_csv(resumo, "resumo_categorias.csv")

    # evolucao_mensal.csv
    mensal = evolucao_mensal.copy()
    mensal["total"]        = mensal["total"].round(2)
    mensal["variacao_pct"] = mensal["variacao_pct"].round(2).astype(str).replace("nan", "-") + "%"
    mensal.loc[mensal["variacao_pct"].str.startswith("nan"), "variacao_pct"] = "-"
    _salvar_csv(mensal, "evolucao_mensal.csv", index=False)

    print("   ✅ CSVs exportados em outputs/")


def _salvar_csv(df: pd.DataFrame, nome: str, index: bool = True) -> None:
    caminho = os.path.join(OUTPUT_DIR, nome)
    df.to_csv(caminho, index=index, sep=";", decimal=",", encoding="utf-8-sig")
    print(f"   💾 {caminho}")