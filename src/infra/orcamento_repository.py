import sqlite3
from typing import List

import pandas as pd

from src.domain.entities import Orcamento


class OrcamentoRepository:
    'Extensao II: gerencia a persistência dos orçamestos de fornecedores no banco de dados SQLite.'

    def __init__(self, db_name='dados_ong_ibis.db'):
        self.db_name = db_name

    def _get_connection(self):
        'Abre uma conexão com bando e garante que a tabela existe.'
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        self._garantir_tabela(cursor)
        conn.commit()
        return conn

    def _garantir_tabela(self, cursor):
        'Cria a tabela de orçamentos se ela não existir.'
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS orcamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                fornecedor TEXT NOT NULL,
                item TEXT NOT NULL,
                preco_unitario REAL NOT NULL,
                frete REAL NOT NULL,
                prazo_entrega_dias INTEGER NOT NULL,
                quantidade_minima INTEGER NOT NULL,
                aceita_retirada INTEGER NOT NULL,
                data_registro TEXT NOT NULL
            )
        ''')

    def salvar(self, orcamento: Orcamento):
        'Valida e salva um orçamento no banco de dados.'
        orcamento.validar()

        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO orcamentos (
                fornecedor,
                item,
                preco_unitario,
                frete,
                prazo_entrega_dias,
                quantidade_minima,
                aceita_retirada,
                data_registro
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            orcamento.fornecedor,
            orcamento.item,
            orcamento.preco_unitario,
            orcamento.frete,
            orcamento.prazo_entrega_dias,
            orcamento.quantidade_minima,
            int(orcamento.aceita_retirada),
            orcamento.data_registro
        ))
        conn.commit()
        conn.close()

    def buscar_todos(self) -> pd.DataFrame:
        'Retorna todos os orçamentos em um DtaFrame (usado na tabela da tela ).'
        conn = self._get_connection()
        df = pd.read_sql_query(
            'SELECT * FROM orcamentos ORDER BY item, fornecedor', conn)
        conn.close()
        return df

    def buscar_por_item(self, item: str) -> List[Orcamento]:
        'Retorna os orçamentos de um item como entidades (usado no comparador).'
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, fornecedor, item, preco_unitario, frete, prazo_entrega_dias,
                   quantidade_minima, aceita_retirada, data_registro
            FROM orcamentos
            WHERE item = ?
            ''', (item,))
        linhas = cursor.fetchall()
        conn.close()

        orcamentos = []
        for linha in linhas:
            orcamentos.append(Orcamento(
                id=linha[0],
                fornecedor=linha[1],
                item=linha[2],
                preco_unitario=linha[3],
                frete=linha[4],
                prazo_entrega_dias=linha[5],
                quantidade_minima=linha[6],
                aceita_retirada=bool(linha[7]),
                data_registro=linha[8]
            ))
        return orcamentos

    def excluir(self, id_orcamento: int):
        'Remove um orçamento (para corrigir um lançamento errado).'
        conn = self._get_connection()
        conn.execute("DELETE FROM orcamentos WHERE id = ?", (id_orcamento,))
        conn.commit()
        conn.close()
