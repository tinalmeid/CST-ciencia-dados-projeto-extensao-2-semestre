'''Importa os orçamentos do CSV para o repositório de orçamentos.'''

import csv
import sys

from src.domain.entities import Orcamento
from src.infra.orcamento_repository import OrcamentoRepository

# Uso: python importar_orcamentos.py [caminho do CSV]
# Importa os orçamentos enviados pela ONG. Cada linha passa pela validação
# da entidade Orcamento. Fornecedor + item que já existem no banco são pulados.
if __name__ == "__main__":
    caminho = sys.argv[1] if len(sys.argv) > 1 else "dados/orcamentos_2026.csv"
    repo = OrcamentoRepository()

    df = repo.buscar_todos()
    ja_cadastrados = set(zip(df['fornecedor'], df['item']))

    importados = 0
    pulados = 0
    with open(caminho, encoding='utf-8') as arquivo:
        for linha in csv.DictReader(arquivo):
            if (linha['fornecedor'], linha['item']) in ja_cadastrados:
                pulados += 1
                continue

            repo.salvar(Orcamento(
                fornecedor=linha['fornecedor'],
                item=linha['item'],
                preco_unitario=float(linha['preco_unitario']),
                frete=float(linha['frete']),
                prazo_entrega_dias=int(linha['prazo_entrega_dias']),
                quantidade_minima=int(linha['quantidade_minima']),
                aceita_retirada=(linha['aceita_retirada'] == "Sim")
            ))
            importados += 1

    print(f"{importados} orçamentos importados, {pulados} já existiam.")
