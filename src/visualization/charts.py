"""Geração e salvamento de todos os gráficos do projeto."""

import os
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.patches as mpatches
import pandas as pd

from src.ingestion.categories import COLORS

OUTPUT_DIR: str = "outputs"

_FMT_BRL = mticker.FuncFormatter(lambda x, _: f"R${x:,.0f}")


def gerar_todos_graficos(df: pd.DataFrame, por_categoria: pd.Series, por_mes: pd.Series) -> None:
    """Gera e salva todos os gráficos em outputs/."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    grafico_pizza(por_categoria)
    grafico_barras(por_categoria)
    grafico_linha_mensal(por_mes)
    grafico_linha_categorias(df)
    grafico_distribuicao(df)
    grafico_dia_semana(df)


def grafico_pizza(por_categoria: pd.Series) -> None:
    """Salva gráfico de rosca com distribuição percentual por categoria."""
    cats   = por_categoria.index.tolist()
    totais = por_categoria.values
    cores  = [COLORS.get(c, "#888780") for c in cats]

    fig, ax = plt.subplots(figsize=(7, 5))
    _, _, autotexts = ax.pie(
        totais, labels=cats, colors=cores, autopct="%1.1f%%",
        startangle=140, wedgeprops={"linewidth": 0.5, "edgecolor": "white"}, pctdistance=0.82,
    )
    for at in autotexts:
        at.set_fontsize(9)
    ax.add_patch(plt.Circle((0, 0), 0.58, fc="white"))
    ax.text(0, 0, f"R$ {totais.sum():,.0f}", ha="center", va="center", fontsize=11, fontweight="bold", color="#333")
    ax.set_title("Distribuição de Gastos por Categoria", fontsize=13, fontweight="bold", pad=16)
    plt.tight_layout()
    _salvar("grafico_pizza.png")


def grafico_barras(por_categoria: pd.Series) -> None:
    """Salva gráfico de barras horizontais com total por categoria."""
    cats   = por_categoria.index.tolist()
    totais = por_categoria.values
    cores  = [COLORS.get(c, "#888780") for c in cats]

    fig, ax = plt.subplots(figsize=(9, max(3, len(cats) * 0.8)))
    bars = ax.barh(cats[::-1], totais[::-1], color=cores[::-1], edgecolor="white", linewidth=0.5, height=0.6)
    for bar, val in zip(bars, totais[::-1]):
        ax.text(bar.get_width() * 1.01, bar.get_y() + bar.get_height() / 2,
                f"R$ {val:,.2f}", va="center", fontsize=9, color="#444")
    ax.set_xlabel("Total gasto (R$)")
    ax.set_title("Total de Gastos por Categoria", fontsize=13, fontweight="bold")
    ax.xaxis.set_major_formatter(_FMT_BRL)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    _salvar("grafico_barras.png")


def grafico_linha_mensal(por_mes: pd.Series) -> None:
    """Salva gráfico de linha com evolução mensal dos gastos."""
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(por_mes.index, por_mes.values, marker="o", color="#1D9E75",
            linewidth=2.2, markersize=8, markerfacecolor="white", markeredgewidth=2)
    ax.fill_between(por_mes.index, por_mes.values, alpha=0.1, color="#1D9E75")
    for mes, val in zip(por_mes.index, por_mes.values):
        ax.annotate(f"R$ {val:,.0f}", xy=(mes, val), xytext=(0, 12),
                    textcoords="offset points", ha="center", fontsize=9, color="#444")
    ax.set_title("Evolução dos Gastos por Mês", fontsize=13, fontweight="bold")
    ax.set_xlabel("Mês")
    ax.set_ylabel("Total gasto (R$)")
    ax.yaxis.set_major_formatter(_FMT_BRL)
    ax.tick_params(axis="x", rotation=30)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    _salvar("grafico_linha_mensal.png")


def grafico_linha_categorias(df: pd.DataFrame) -> None:
    """Salva gráfico de linha com evolução de cada categoria ao longo dos meses."""
    cat_mensal = df.groupby(["mes", "categoria"])["valor_abs"].sum().unstack(fill_value=0)
    fig, ax = plt.subplots(figsize=(11, 5))
    for cat in cat_mensal.columns:
        ax.plot(cat_mensal.index, cat_mensal[cat], marker="o", label=cat,
                color=COLORS.get(cat, "#888780"), linewidth=1.8, markersize=5)
    ax.set_title("Gastos por Categoria ao Longo dos Meses", fontsize=13, fontweight="bold")
    ax.set_xlabel("Mês")
    ax.set_ylabel("Total gasto (R$)")
    ax.yaxis.set_major_formatter(_FMT_BRL)
    ax.tick_params(axis="x", rotation=30)
    ax.legend(title="Categoria", bbox_to_anchor=(1.01, 1), loc="upper left", fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    _salvar("grafico_linha_categorias.png")


def grafico_distribuicao(df: pd.DataFrame) -> None:
    """Salva histograma e boxplot com distribuição dos valores de despesa."""
    fig, axes = plt.subplots(1, 2, figsize=(13, 4))
    fig.suptitle("Distribuição dos Valores de Despesa", fontsize=13, fontweight="bold")

    media, mediana = df["valor_abs"].mean(), df["valor_abs"].median()
    axes[0].hist(df["valor_abs"], bins=20, color="#378ADD", edgecolor="white", linewidth=0.5)
    axes[0].axvline(media,   color="#E24B4A", linestyle="--", linewidth=1.5, label=f"Média: R$ {media:,.2f}")
    axes[0].axvline(mediana, color="#1D9E75", linestyle="--", linewidth=1.5, label=f"Mediana: R$ {mediana:,.2f}")
    axes[0].set(xlabel="Valor (R$)", ylabel="Frequência", title="Histograma")
    axes[0].legend(fontsize=9)
    axes[0].spines[["top", "right"]].set_visible(False)

    cats_ordered = df.groupby("categoria")["valor_abs"].median().sort_values(ascending=False).index
    bp = axes[1].boxplot(
        [df.loc[df["categoria"] == c, "valor_abs"].values for c in cats_ordered],
        labels=cats_ordered, patch_artist=True,
    )
    for patch, cat in zip(bp["boxes"], cats_ordered):
        patch.set_facecolor(COLORS.get(cat, "#888780"))
        patch.set_alpha(0.7)
    axes[1].set(xlabel="Categoria", ylabel="Valor (R$)", title="Boxplot por Categoria")
    axes[1].tick_params(axis="x", rotation=20)
    axes[1].spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    _salvar("grafico_distribuicao.png")


def grafico_dia_semana(df: pd.DataFrame) -> None:
    """Salva gráfico de barras com total de gastos por dia da semana."""
    ORDER_PT: dict[str, str] = {
        "Monday": "Segunda", "Tuesday": "Terca", "Wednesday": "Quarta",
        "Thursday": "Quinta", "Friday": "Sexta", "Saturday": "Sabado", "Sunday": "Domingo",
    }
    ORDER = list(ORDER_PT.values())
    por_dia = df.copy().assign(dia_pt=df["dia_semana"].map(ORDER_PT)) \
                .groupby("dia_pt")["valor_abs"].sum().reindex(ORDER).fillna(0)
    cores = ["#E24B4A" if d in ("Sabado", "Domingo") else "#378ADD" for d in ORDER]

    fig, ax = plt.subplots(figsize=(9, 4))
    ax.bar(por_dia.index, por_dia.values, color=cores, edgecolor="white", linewidth=0.5)
    ax.set_title("Total de Gastos por Dia da Semana", fontsize=13, fontweight="bold")
    ax.set(xlabel="Dia da semana", ylabel="Total gasto (R$)")
    ax.yaxis.set_major_formatter(_FMT_BRL)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(handles=[
        mpatches.Patch(color="#378ADD", label="Dias uteis"),
        mpatches.Patch(color="#E24B4A", label="Final de semana"),
    ], fontsize=9)
    plt.tight_layout()
    _salvar("grafico_dia_semana.png")


def _salvar(nome: str) -> None:
    """Salva a figura atual em outputs/ e fecha."""
    plt.savefig(os.path.join(OUTPUT_DIR, nome), bbox_inches="tight", dpi=150)
    plt.close()