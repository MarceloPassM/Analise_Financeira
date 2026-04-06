"""
visualizer.py
=============
Geração de todos os gráficos do projeto (RF05).

Gráficos gerados:
    - pizza      : distribuição percentual por categoria
    - barras     : total por categoria (horizontal)
    - linha      : evolução mensal dos gastos
    - linha_cat  : evolução por categoria ao longo dos meses
    - histograma : distribuição dos valores + boxplot
    - semana     : gastos por dia da semana
"""

import os
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import seaborn as sns
import pandas as pd

from src.categories import COLORS

OUTPUT_DIR = "outputs"


def _salvar(nome: str) -> None:
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    caminho = os.path.join(OUTPUT_DIR, nome)
    plt.savefig(caminho, bbox_inches="tight", dpi=150)
    plt.close()
    print(f"   💾 {caminho}")


def grafico_pizza(por_categoria: pd.Series) -> None:
    """
    Gráfico de rosca — distribuição percentual dos gastos por categoria (RF05).

    Parâmetros
    ----------
    por_categoria : pd.Series
        Series com índice = categoria e valores = total gasto.
    """
    cats   = por_categoria.index.tolist()
    totais = por_categoria.values
    cores  = [COLORS.get(c, "#888780") for c in cats]
    total  = totais.sum()

    fig, ax = plt.subplots(figsize=(7, 5))
    wedges, texts, autotexts = ax.pie(
        totais,
        labels=cats,
        colors=cores,
        autopct="%1.1f%%",
        startangle=140,
        wedgeprops={"linewidth": 0.5, "edgecolor": "white"},
        pctdistance=0.82,
    )
    for at in autotexts:
        at.set_fontsize(9)

    centro = plt.Circle((0, 0), 0.58, fc="white")
    ax.add_patch(centro)
    ax.text(0, 0, f"R$ {total:,.0f}", ha="center", va="center",
            fontsize=11, fontweight="bold", color="#333")

    ax.set_title("Distribuição de Gastos por Categoria", fontsize=13, fontweight="bold", pad=16)
    plt.tight_layout()
    _salvar("grafico_pizza.png")


def grafico_barras(por_categoria: pd.Series) -> None:
    """
    Gráfico de barras horizontais — comparativo por categoria (RF05).

    Parâmetros
    ----------
    por_categoria : pd.Series
        Series com índice = categoria e valores = total gasto.
    """
    cats   = por_categoria.index.tolist()
    totais = por_categoria.values
    cores  = [COLORS.get(c, "#888780") for c in cats]

    fig, ax = plt.subplots(figsize=(9, max(3, len(cats) * 0.8)))
    bars = ax.barh(cats[::-1], totais[::-1], color=cores[::-1],
                   edgecolor="white", linewidth=0.5, height=0.6)

    for bar, val in zip(bars, totais[::-1]):
        ax.text(bar.get_width() + bar.get_width() * 0.01,
                bar.get_y() + bar.get_height() / 2,
                f"R$ {val:,.2f}", va="center", fontsize=9, color="#444")

    ax.set_xlabel("Total gasto (R$)")
    ax.set_title("Total de Gastos por Categoria", fontsize=13, fontweight="bold")
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"R${x:,.0f}"))
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    _salvar("grafico_barras.png")


def grafico_linha_mensal(por_mes: pd.Series) -> None:
    """
    Gráfico de linha — evolução mensal dos gastos (RF05 e RF07).

    Parâmetros
    ----------
    por_mes : pd.Series
        Series com índice = 'AAAA-MM' e valores = total gasto.
    """
    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(por_mes.index, por_mes.values,
            marker="o", color="#1D9E75", linewidth=2.2,
            markersize=8, markerfacecolor="white", markeredgewidth=2)
    ax.fill_between(por_mes.index, por_mes.values, alpha=0.1, color="#1D9E75")

    for mes, val in zip(por_mes.index, por_mes.values):
        ax.annotate(f"R$ {val:,.0f}", xy=(mes, val),
                    xytext=(0, 12), textcoords="offset points",
                    ha="center", fontsize=9, color="#444")

    ax.set_title("Evolução dos Gastos por Mês", fontsize=13, fontweight="bold")
    ax.set_xlabel("Mês")
    ax.set_ylabel("Total gasto (R$)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"R${x:,.0f}"))
    ax.tick_params(axis="x", rotation=30)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    _salvar("grafico_linha_mensal.png")


def grafico_linha_categorias(df: pd.DataFrame) -> None:
    """
    Gráfico de linha — evolução por categoria ao longo dos meses (RF05 e RF07).

    Parâmetros
    ----------
    df : pd.DataFrame
        DataFrame completo de despesas.
    """
    cat_mensal = (
        df.groupby(["mes", "categoria"])["valor_abs"]
        .sum()
        .unstack(fill_value=0)
    )

    fig, ax = plt.subplots(figsize=(11, 5))
    for cat in cat_mensal.columns:
        ax.plot(cat_mensal.index, cat_mensal[cat],
                marker="o", label=cat, color=COLORS.get(cat, "#888780"),
                linewidth=1.8, markersize=5)

    ax.set_title("Gastos por Categoria ao Longo dos Meses", fontsize=13, fontweight="bold")
    ax.set_xlabel("Mês")
    ax.set_ylabel("Total gasto (R$)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"R${x:,.0f}"))
    ax.tick_params(axis="x", rotation=30)
    ax.legend(title="Categoria", bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    _salvar("grafico_linha_categorias.png")


def grafico_distribuicao(df: pd.DataFrame) -> None:
    """
    Histograma + boxplot — distribuição dos valores de despesa (EDA).

    Parâmetros
    ----------
    df : pd.DataFrame
    """
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    fig.suptitle("Distribuição dos Valores de Despesa", fontsize=13, fontweight="bold")

    axes[0].hist(df["valor_abs"], bins=20, color="#378ADD",
                 edgecolor="white", linewidth=0.5)
    axes[0].axvline(df["valor_abs"].mean(), color="#E24B4A", linestyle="--",
                    linewidth=1.5, label=f"Média: R$ {df['valor_abs'].mean():,.2f}")
    axes[0].axvline(df["valor_abs"].median(), color="#1D9E75", linestyle="--",
                    linewidth=1.5, label=f"Mediana: R$ {df['valor_abs'].median():,.2f}")
    axes[0].set_xlabel("Valor (R$)")
    axes[0].set_ylabel("Frequência")
    axes[0].set_title("Histograma")
    axes[0].legend(fontsize=9)
    axes[0].spines[["top", "right"]].set_visible(False)

    cats_ordered = df.groupby("categoria")["valor_abs"].median().sort_values(ascending=False).index
    data_box = [df[df["categoria"] == c]["valor_abs"].values for c in cats_ordered]
    bp = axes[1].boxplot(data_box, labels=cats_ordered, patch_artist=True)
    for patch, cat in zip(bp["boxes"], cats_ordered):
        patch.set_facecolor(COLORS.get(cat, "#888780"))
        patch.set_alpha(0.7)
    axes[1].set_xlabel("Categoria")
    axes[1].set_ylabel("Valor (R$)")
    axes[1].set_title("Boxplot por Categoria")
    axes[1].tick_params(axis="x", rotation=20)
    axes[1].spines[["top", "right"]].set_visible(False)

    plt.tight_layout()
    _salvar("grafico_distribuicao.png")


def grafico_dia_semana(df: pd.DataFrame) -> None:
    """
    Gráfico de barras — total de gastos por dia da semana.

    Parâmetros
    ----------
    df : pd.DataFrame
    """
    ORDER_PT = {
        "Monday": "Segunda", "Tuesday": "Terça", "Wednesday": "Quarta",
        "Thursday": "Quinta", "Friday": "Sexta",
        "Saturday": "Sábado", "Sunday": "Domingo",
    }
    ORDER = list(ORDER_PT.values())

    df = df.copy()
    df["dia_pt"] = df["dia_semana"].map(ORDER_PT)
    por_dia = df.groupby("dia_pt")["valor_abs"].sum().reindex(ORDER).fillna(0)

    cores = ["#E24B4A" if d in ("Sábado", "Domingo") else "#378ADD" for d in ORDER]

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(por_dia.index, por_dia.values, color=cores, edgecolor="white", linewidth=0.5)
    ax.set_title("Total de Gastos por Dia da Semana", fontsize=13, fontweight="bold")
    ax.set_xlabel("Dia da semana")
    ax.set_ylabel("Total gasto (R$)")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"R${x:,.0f}"))
    ax.spines[["top", "right"]].set_visible(False)

    legend = [
        mpatches.Patch(color="#378ADD", label="Dias úteis"),
        mpatches.Patch(color="#E24B4A", label="Final de semana"),
    ]
    ax.legend(handles=legend, fontsize=9)
    plt.tight_layout()
    _salvar("grafico_dia_semana.png")


def gerar_todos_graficos(df: pd.DataFrame, por_categoria: pd.Series, por_mes: pd.Series) -> None:
    """
    Gera e salva todos os gráficos do projeto em outputs/.

    Parâmetros
    ----------
    df            : pd.DataFrame  — dataset completo
    por_categoria : pd.Series     — total por categoria
    por_mes       : pd.Series     — total por mês
    """
    print("\n📊 Gerando gráficos...")
    grafico_pizza(por_categoria)
    grafico_barras(por_categoria)
    grafico_linha_mensal(por_mes)
    grafico_linha_categorias(df)
    grafico_distribuicao(df)
    grafico_dia_semana(df)
    print("   ✅ Todos os gráficos salvos em outputs/")