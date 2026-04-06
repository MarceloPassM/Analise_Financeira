# 📊 Analisador de Gastos Pessoais

Pipeline de análise exploratória de despesas pessoais a partir de arquivos CSV.  
Desenvolvido em Python puro com pandas, numpy, matplotlib e seaborn.

---

## 🚀 Como executar

### 1. Clone o repositório
```bash
git clone https://github.com/seu-usuario/analisador-gastos.git
cd analisador-gastos
```

### 2. Instale as dependências
```bash
pip install -r requirements.txt
```

### 3. Execute
```bash
# Com o arquivo de exemplo
python main.py

# Com o seu próprio CSV
python main.py data/meu_arquivo.csv
```

---

## 📂 Estrutura do projeto

```
analisador-gastos/
│
├── main.py                  # Ponto de entrada
├── requirements.txt
├── README.md
│
├── src/
│   ├── __init__.py
│   ├── categories.py        # Categorias e palavras-chave
│   ├── loader.py            # Importação e limpeza do CSV
│   ├── analyzer.py          # Métricas, insights e filtros
│   ├── visualizer.py        # Geração de gráficos
│   ├── exporter.py          # Exportação de CSVs
│   └── pipeline.py          # Orquestração de todas as etapas
│
├── data/
│   └── exemplo_gastos.csv   # CSV de exemplo
│
└── outputs/                 # Gerado ao rodar (gráficos + CSVs)
```

---

## 📋 Formato do CSV

```csv
data,descricao,valor
2026-03-01,Mercado Extra,-189.50
2026-03-02,Uber,-28.90
```

| Coluna      | Formato                          | Exemplo         |
|-------------|----------------------------------|-----------------|
| `data`      | `AAAA-MM-DD`                     | `2026-03-15`    |
| `descricao` | Texto livre                      | `Mercado Extra` |
| `valor`     | Número negativo (ponto decimal)  | `-189.50`       |

> **Exportando do Google Sheets ou Excel:** os dados precisam começar na célula A1, sem linhas ou colunas vazias antes. Caso contrário o CSV será gerado com vírgulas extras e o programa não conseguirá ler o arquivo.

---

## ⚙️ Funcionalidades

| RF   | Funcionalidade       | Implementação                              |
|------|----------------------|--------------------------------------------|
| RF01 | Importação de dados  | `loader.py` → `pd.read_csv`               |
| RF02 | Limpeza de dados     | `loader.py` → tratamento de nulos e tipos |
| RF03 | Categorização        | `categories.py` → palavras-chave          |
| RF04 | Análises descritivas | `analyzer.py` → métricas e agregações     |
| RF05 | Visualizações        | `visualizer.py` → 6 tipos de gráfico      |
| RF06 | Insights automáticos | `analyzer.py` → `gerar_insights()`        |
| RF07 | Análise temporal     | mensal, por categoria, por dia da semana   |
| RF08 | Filtros              | `filtrar_por_categoria / filtrar_por_periodo` |
| RF09 | Exportação           | `exporter.py` → CSVs e PNGs em outputs/   |

---

## 📊 Gráficos gerados

| Arquivo                        | Descrição                              |
|-------------------------------|----------------------------------------|
| `grafico_pizza.png`            | Distribuição percentual por categoria  |
| `grafico_barras.png`           | Total em reais por categoria           |
| `grafico_linha_mensal.png`     | Evolução dos gastos mês a mês          |
| `grafico_linha_categorias.png` | Evolução de cada categoria por mês     |
| `grafico_distribuicao.png`     | Histograma + boxplot dos valores       |
| `grafico_dia_semana.png`       | Gastos por dia da semana               |

---

## ✏️ Personalizando as categorias

Se uma despesa não for reconhecida, ela é automaticamente classificada como **"Outros"**.

Para corrigir, edite o arquivo `src/categories.py`:

### Adicionando palavras-chave a uma categoria existente

```python
"Saúde": [
    "farmacia", "remedio", "medico", ...,
    "cabelo", "barbearia", "salão"   # ← adicione aqui
],
```

### Criando uma categoria nova

**1. Adicione o bloco no dicionário `CATEGORIES`:**
```python
"Educação": [
    "curso", "faculdade", "livro", "udemy", "alura", "mensalidade escolar"
],
```

**2. Adicione a cor no dicionário `COLORS`:**
```python
COLORS = {
    ...
    "Educação": "#7F77DD",
}
```

Pronto — na próxima execução a nova categoria já aparece nos gráficos e nos relatórios.

---

## 🛠️ Tecnologias

| Biblioteca   | Uso                                        |
|--------------|--------------------------------------------|
| `pandas`     | Importação, limpeza, aggregações, filtros  |
| `numpy`      | Estatísticas (desvio padrão, correlação)   |
| `matplotlib` | Gráficos base                              |
| `seaborn`    | Estilo e boxplot                           |

---

## 📄 Licença

MIT License