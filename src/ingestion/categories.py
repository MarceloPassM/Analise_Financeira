"""Define as categorias de despesas e a lógica de categorização automática."""

CATEGORIES: dict[str, list[str]] = {
    "Alimentação": [
        "mercado", "supermercado", "padaria", "restaurante", "lanche",
        "ifood", "delivery", "pizza", "burguer", "hamburguer", "sushi",
        "cafe", "açougue", "hortifruti", "feira", "almoço", "jantar",
        "fast food", "sorveteria", "calebitos", "doces", "confeitaria",
    ],
    "Transporte": [
        "uber", "99", "taxi", "táxi", "metrô", "metro", "onibus", "ônibus",
        "combustivel", "combustível", "gasolina", "posto", "estacionamento",
        "pedagio", "pedágio", "brt", "trem", "passagem", "bilhete",
    ],
    "Lazer": [
        "netflix", "spotify", "cinema", "show", "ingresso", "amazon prime",
        "disney", "hbo", "jogo", "steam", "xbox", "viagem", "hotel",
        "bar", "balada", "teatro", "parque", "superbet", "bolão",
        "aposta", "bet", "futebol",
    ],
    "Contas": [
        "conta", "energia", "agua", "água", "luz", "internet", "telefone",
        "celular", "aluguel", "condominio", "condomínio", "seguro",
        "financiamento", "parcela", "mensalidade", "academia", "anuidade",
    ],
    "Saúde": [
        "farmacia", "farmácia", "remedio", "remédio", "medico", "médico",
        "consulta", "plano de saude", "dentista", "hospital", "exame",
        "laboratorio", "laboratório", "drogaria", "psicólogo",
    ],
}

COLORS: dict[str, str] = {
    "Alimentação": "#1D9E75",
    "Transporte":  "#378ADD",
    "Lazer":       "#EF9F27",
    "Contas":      "#E24B4A",
    "Saúde":       "#D4537E",
    "Outros":      "#888780",
}


def categorize(descricao: str) -> str:
    """Retorna a categoria da despesa com base em palavras-chave da descrição."""
    desc = str(descricao).lower()
    for categoria, keywords in CATEGORIES.items():
        if any(kw in desc for kw in keywords):
            return categoria
    return "Outros"