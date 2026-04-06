"""Impressão do relatório de análise no terminal."""

import pandas as pd

SIMBOLO: dict[str, str] = {"alerta": "[!]", "atencao": "[~]", "positivo": "[+]"}


def imprimir_relatorio(metricas: dict, resumo_cat: pd.DataFrame,
                       evolucao: pd.DataFrame, insights: list[dict]) -> None:
    """Imprime o relatório completo no terminal."""
    _imprimir_metricas(metricas)
    _imprimir_categorias(resumo_cat)
    _imprimir_mensal(evolucao)
    _imprimir_insights(insights)


def _imprimir_metricas(m: dict) -> None:
    """Imprime bloco de resumo financeiro."""
    linhas = [
        f"  Total gasto:        R$ {m['total_gasto']:>10,.2f}",
        f"  Media diaria:       R$ {m['media_diaria']:>10,.2f}",
        f"  Media mensal:       R$ {m['media_mensal']:>10,.2f}",
        f"  N. de transacoes:   {m['n_transacoes']:>12}",
        f"  Maior despesa:      R$ {m['maior_despesa']['valor']:>10,.2f}  ({m['maior_despesa']['descricao']})",
        f"  Menor despesa:      R$ {m['menor_despesa']['valor']:>10,.2f}  ({m['menor_despesa']['descricao']})",
    ]
    _bloco("RESUMO FINANCEIRO", linhas)


def _imprimir_categorias(resumo: pd.DataFrame) -> None:
    """Imprime bloco de gastos por categoria com barra proporcional."""
    linhas = [
        "  {:<14} {:<25} {:5.1f}%  R$ {:,.2f}".format(
            cat, "#" * int(row["percentual"] / 4), row["percentual"], row["total"]
        )
        for cat, row in resumo.iterrows()
    ]
    _bloco("GASTOS POR CATEGORIA", linhas)


def _imprimir_mensal(evolucao: pd.DataFrame) -> None:
    """Imprime bloco de evolução mensal."""
    linhas = []
    for _, row in evolucao.iterrows():
        variacao = f"{row['variacao_pct']:+.1f}%" if pd.notna(row["variacao_pct"]) else "  -  "
        linhas.append(f"  {row['mes']}    R$ {row['total']:>10,.2f}    {variacao}")
    _bloco("EVOLUCAO MENSAL", linhas)


def _imprimir_insights(insights: list[dict]) -> None:
    """Imprime bloco de insights automáticos."""
    print("\n" + "-" * 45)
    print("  INSIGHTS AUTOMATICOS")
    print("-" * 45)
    for ins in insights:
        print(f"\n  {SIMBOLO.get(ins['tipo'], '-')} {ins['titulo']}")
        print(f"     {ins['texto']}")
    print("\n" + "-" * 45)


def _bloco(titulo: str, linhas: list[str]) -> None:
    """Imprime um bloco formatado com título e linhas."""
    print(f"\n  {titulo}\n" + "-" * 45)
    print("\n".join(linhas))
    print("-" * 45)