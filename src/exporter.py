"""
exporter.py
===========
Exportação dos resultados da análise para arquivos Excel (RF09).

Arquivos gerados em outputs/:
    - gastos_tratados.xlsx    : dataset completo tratado e categorizado
    - resumo_categorias.xlsx  : total, percentual e média por categoria
    - evolucao_mensal.xlsx    : total e variação mês a mês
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
    Exporta os principais resultados da análise como arquivos Excel.

    Parâmetros
    ----------
    df              : pd.DataFrame  — dataset tratado e categorizado
    resumo_cat      : pd.DataFrame  — resumo por categoria
    evolucao_mensal : pd.DataFrame  — evolução mensal com variação
    """
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    _exportar_gastos_tratados(df)
    _exportar_resumo_categorias(resumo_cat)
    _exportar_evolucao_mensal(evolucao_mensal)

    print("   ✅ Arquivos exportados em outputs/")


def _exportar_gastos_tratados(df: pd.DataFrame) -> None:
    caminho = os.path.join(OUTPUT_DIR, "gastos_tratados.xlsx")

    export = df[["data", "descricao", "categoria", "valor_abs", "mes"]].copy()
    export.columns = ["Data", "Descrição", "Categoria", "Valor (R$)", "Mês"]
    export["Valor (R$)"] = export["Valor (R$)"].round(2)

    with pd.ExcelWriter(caminho, engine="openpyxl") as writer:
        export.to_excel(writer, index=False, sheet_name="Gastos")
        ws = writer.sheets["Gastos"]

        # Largura das colunas
        ws.column_dimensions["A"].width = 14
        ws.column_dimensions["B"].width = 30
        ws.column_dimensions["C"].width = 16
        ws.column_dimensions["D"].width = 14
        ws.column_dimensions["E"].width = 12

        # Formato de data e moeda
        for row in ws.iter_rows(min_row=2, min_col=1, max_col=1):
            for cell in row:
                cell.number_format = "DD/MM/YYYY"

        for row in ws.iter_rows(min_row=2, min_col=4, max_col=4):
            for cell in row:
                cell.number_format = 'R$ #,##0.00'

    print(f"   💾 {caminho}")


def _exportar_resumo_categorias(resumo_cat: pd.DataFrame) -> None:
    caminho = os.path.join(OUTPUT_DIR, "resumo_categorias.xlsx")

    export = resumo_cat.copy().reset_index()
    export.columns = ["Categoria", "Total (R$)", "Transações", "Média (R$)", "Percentual (%)"]
    export["Total (R$)"]    = export["Total (R$)"].round(2)
    export["Média (R$)"]    = export["Média (R$)"].round(2)
    export["Percentual (%)"] = export["Percentual (%)"].round(2)

    with pd.ExcelWriter(caminho, engine="openpyxl") as writer:
        export.to_excel(writer, index=False, sheet_name="Categorias")
        ws = writer.sheets["Categorias"]

        ws.column_dimensions["A"].width = 16
        ws.column_dimensions["B"].width = 14
        ws.column_dimensions["C"].width = 14
        ws.column_dimensions["D"].width = 14
        ws.column_dimensions["E"].width = 16

        for row in ws.iter_rows(min_row=2, min_col=2, max_col=2):
            for cell in row:
                cell.number_format = 'R$ #,##0.00'

        for row in ws.iter_rows(min_row=2, min_col=4, max_col=4):
            for cell in row:
                cell.number_format = 'R$ #,##0.00'

        for row in ws.iter_rows(min_row=2, min_col=5, max_col=5):
            for cell in row:
                cell.number_format = '0.00"%"'

    print(f"   💾 {caminho}")


def _exportar_evolucao_mensal(evolucao_mensal: pd.DataFrame) -> None:
    caminho = os.path.join(OUTPUT_DIR, "evolucao_mensal.xlsx")

    export = evolucao_mensal.copy()
    export.columns = ["Mês", "Total (R$)", "Variação (%)"]
    export["Total (R$)"]   = export["Total (R$)"].round(2)
    export["Variação (%)"] = export["Variação (%)"].round(2)

    with pd.ExcelWriter(caminho, engine="openpyxl") as writer:
        export.to_excel(writer, index=False, sheet_name="Mensal")
        ws = writer.sheets["Mensal"]

        ws.column_dimensions["A"].width = 12
        ws.column_dimensions["B"].width = 14
        ws.column_dimensions["C"].width = 14

        for row in ws.iter_rows(min_row=2, min_col=2, max_col=2):
            for cell in row:
                cell.number_format = 'R$ #,##0.00'

        for row in ws.iter_rows(min_row=2, min_col=3, max_col=3):
            for cell in row:
                cell.number_format = '0.00"%"'

    print(f"   💾 {caminho}")