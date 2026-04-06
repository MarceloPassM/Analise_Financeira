"""
Analisador de Gastos Pessoais
==============================
Ponto de entrada principal do sistema.

Uso:
    python main.py                          # usa o CSV de exemplo
    python main.py data/meu_arquivo.csv     # usa seu próprio CSV
"""

import sys
from src.pipeline import executar_pipeline


if __name__ == "__main__":
    filepath = sys.argv[1] if len(sys.argv) > 1 else "data/exemplo_gastos.csv"
    executar_pipeline(filepath)