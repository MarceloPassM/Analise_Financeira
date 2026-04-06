"""Exportação dos resultados da análise para arquivos Excel."""

import os
import pandas as pd
from openpyxl.worksheet.worksheet import Worksheet

OUTPUT_DIR: str = "outputs"


def exportar_resultados(df: pd.DataFrame, resumo_cat: pd.DataFrame,
                        evolucao_mensal: pd.DataFrame) -> None:
    """Exporta os três relatórios em Excel para outputs/."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    _exportar_gastos_tratados(df)
    _exportar_resumo_categorias(resumo_cat)
    _exportar_evolucao_mensal(evolucao_mensal)


def _exportar_gastos_tratados(df: pd.DataFrame) -> None:
    """Exporta o dataset completo tratado e categorizado."""
    export = df[["data", "descricao", "categoria", "valor_abs", "mes"]].copy()
    export.columns = ["Data", "Descricao", "Categoria", "Valor (R$)", "Mes"]
    export["Valor (R$)"] = export["Valor (R$)"].round(2)
    _salvar_xlsx(export, "gastos_tratados.xlsx", "Gastos",
                 widths={"A": 14, "B": 30, "C": 16, "D": 14, "E": 12},
                 formatos={1: "DD/MM/YYYY", 4: "R$ #,##0.00"})


def _exportar_resumo_categorias(resumo_cat: pd.DataFrame) -> None:
    """Exporta o resumo agregado por categoria."""
    export = resumo_cat.copy().reset_index()
    export.columns = ["Categoria", "Total (R$)", "Transacoes", "Media (R$)", "Percentual (%)"]
    export[["Total (R$)", "Media (R$)", "Percentual (%)"]] = \
        export[["Total (R$)", "Media (R$)", "Percentual (%)"]].round(2)
    _salvar_xlsx(export, "resumo_categorias.xlsx", "Categorias",
                 widths={"A": 16, "B": 14, "C": 14, "D": 14, "E": 16},
                 formatos={2: "R$ #,##0.00", 4: "R$ #,##0.00", 5: '0.00"%"'})


def _exportar_evolucao_mensal(evolucao_mensal: pd.DataFrame) -> None:
    """Exporta a evolução mensal com variação percentual."""
    export = evolucao_mensal.copy()
    export.columns = ["Mes", "Total (R$)", "Variacao (%)"]
    export[["Total (R$)", "Variacao (%)"]] = export[["Total (R$)", "Variacao (%)"]].round(2)
    _salvar_xlsx(export, "evolucao_mensal.xlsx", "Mensal",
                 widths={"A": 12, "B": 14, "C": 14},
                 formatos={2: "R$ #,##0.00", 3: '0.00"%"'})


def _salvar_xlsx(df: pd.DataFrame, nome: str, sheet: str,
                 widths: dict[str, int], formatos: dict[int, str]) -> None:
    """Salva DataFrame em Excel com larguras e formatos de célula aplicados."""
    caminho: str = os.path.join(OUTPUT_DIR, nome)
    with pd.ExcelWriter(caminho, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name=sheet)
        ws: Worksheet = writer.sheets[sheet]
        for col, width in widths.items():
            ws.column_dimensions[col].width = width
        for col_idx, fmt in formatos.items():
            for row in ws.iter_rows(min_row=2, min_col=col_idx, max_col=col_idx):
                for cell in row:
                    cell.number_format = fmt
    print(f"  {caminho}")