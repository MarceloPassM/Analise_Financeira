"""
pipeline.py
===========
Orquestra todas as etapas do pipeline de análise:
    1. Importação e limpeza (loader)
    2. Análise descritiva e insights (analyzer)
    3. Visualizações (visualizer)
    4. Exportação (exporter)
    5. Impressão do relatório no terminal
"""

import pandas as pd
from src.loader     import load_and_clean
from src.analyzer   import (
    calcular_metricas,
    resumo_por_categoria,
    resumo_mensal,
    gerar_insights,
)
from src.visualizer import gerar_todos_graficos
from src.exporter   import exportar_resultados


EMOJI = {"alerta": "🔴", "atencao": "🟡", "positivo": "🟢"}


def executar_pipeline(filepath: str) -> None:
    """
    Executa o pipeline completo de análise de gastos pessoais.

    Parâmetros
    ----------
    filepath : str
        Caminho para o arquivo CSV de despesas.
    """
    print("=" * 55)
    print("  📊 ANALISADOR DE GASTOS PESSOAIS")
    print("=" * 55)
    print(f"\n📂 Arquivo: {filepath}")

    print("\n⏳ Carregando e tratando dados...")
    df = load_and_clean(filepath)
    print(f"   ✅ {len(df)} despesas carregadas "
          f"({df['data'].min().date()} → {df['data'].max().date()})")

    metricas      = calcular_metricas(df)
    por_categoria = metricas["por_categoria"]
    por_mes       = metricas["por_mes"]
    resumo_cat    = resumo_por_categoria(df)
    evolucao      = resumo_mensal(df)

    _imprimir_metricas(metricas)
    _imprimir_categorias(resumo_cat)
    _imprimir_mensal(evolucao)

    insights = gerar_insights(df)
    _imprimir_insights(insights)

    gerar_todos_graficos(df, por_categoria, por_mes)

    print("\n📤 Exportando resultados...")
    exportar_resultados(df, resumo_cat, evolucao)

    print("\n" + "=" * 55)
    print("  ✅ ANÁLISE CONCLUÍDA — veja a pasta outputs/")
    print("=" * 55 + "\n")



def _imprimir_metricas(m: dict) -> None:
    print("\n" + "─" * 45)
    print("  RESUMO FINANCEIRO")
    print("─" * 45)
    print(f"  Total gasto:        R$ {m['total_gasto']:>10,.2f}")
    print(f"  Média diária:       R$ {m['media_diaria']:>10,.2f}")
    print(f"  Média mensal:       R$ {m['media_mensal']:>10,.2f}")
    print(f"  Nº de transações:   {m['n_transacoes']:>12}")
    print(f"  Maior despesa:      R$ {m['maior_despesa']['valor']:>10,.2f}"
          f"  ({m['maior_despesa']['descricao']})")
    print(f"  Menor despesa:      R$ {m['menor_despesa']['valor']:>10,.2f}"
          f"  ({m['menor_despesa']['descricao']})")
    print("─" * 45)


def _imprimir_categorias(resumo: pd.DataFrame) -> None:
    print("\n  GASTOS POR CATEGORIA")
    print("─" * 45)
    for cat, row in resumo.iterrows():
        barra = "█" * int(row["percentual"] / 4)
        print(f"  {cat:<14} {barra:<25} {row['percentual']:5.1f}%  R$ {row['total']:,.2f}")
    print("─" * 45)


def _imprimir_mensal(evolucao: pd.DataFrame) -> None:
    print("\n  EVOLUÇÃO MENSAL")
    print("─" * 45)
    for _, row in evolucao.iterrows():
        variacao = f"{row['variacao_pct']:+.1f}%" if pd.notna(row["variacao_pct"]) else "  —  "
        print(f"  {row['mes']}    R$ {row['total']:>10,.2f}    {variacao}")
    print("─" * 45)


def _imprimir_insights(insights: list[dict]) -> None:
    print("\n" + "─" * 45)
    print("  💡 INSIGHTS AUTOMÁTICOS")
    print("─" * 45)
    for ins in insights:
        emoji = EMOJI.get(ins["tipo"], "•")
        print(f"\n  {emoji} {ins['titulo']}")
        print(f"     {ins['texto']}")
    print("\n" + "─" * 45)