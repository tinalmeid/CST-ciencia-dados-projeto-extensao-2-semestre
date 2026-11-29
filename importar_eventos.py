'''Importa os eventos do CSV para o repositório de pesquisas.'''

import sys

from src.infra.importador import importar_pesquisas_csv
from src.infra.repository import PesquisaRepository

# Uso: python importar_eventos.py [caminho do CSV]
if __name__ == "__main__":
    caminho = sys.argv[1] if len(
        sys.argv) > 1 else "dados/pesquisas_eventos_2026.csv"
    total = importar_pesquisas_csv(caminho, PesquisaRepository())
    print(f"{total} pesquisas importadas de {caminho}.")
