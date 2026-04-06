"""Orquestra todas as etapas do pipeline de análise."""

import pandas as pd
from src.ingestion.loader          import load_and_clean
from src.analysis.metrics          import calcular_metricas, resumo_por_categoria, resumo_mensal
from src.analysis.insights         import gerar_insights
from src.visualization.charts      import gerar_todos_graficos
from src.visualization.report      import imprimir_relatorio
from src.export.exporter           import exportar_resultados


def executar_pipeline(filepath: str) -> None:
    """Executa o pipeline completo: carga, análise, visualização e exportação."""
    print("=" * 45)
    print("  ANALISADOR DE GASTOS PESSOAIS")
    print("=" * 45)
    print(f"\nArquivo: {filepath}")

    df: pd.DataFrame = _carregar(filepath)
    metricas         = calcular_metricas(df)
    resumo_cat       = resumo_por_categoria(df)
    evolucao         = resumo_mensal(df)
    insights         = gerar_insights(df)

    imprimir_relatorio(metricas, resumo_cat, evolucao, insights)

    print("\nGerando graficos...")
    gerar_todos_graficos(df, metricas["por_categoria"], metricas["por_mes"])

    print("\nExportando resultados...")
    exportar_resultados(df, resumo_cat, evolucao)

    print("\n" + "=" * 45)
    print("  ANALISE CONCLUIDA — veja outputs/")
    print("=" * 45 + "\n")


def _carregar(filepath: str) -> pd.DataFrame:
    """Carrega os dados e exibe o resumo da carga."""
    df: pd.DataFrame = load_and_clean(filepath)
    print(f"{len(df)} despesas carregadas ({df['data'].min().date()} -> {df['data'].max().date()})")
    return df