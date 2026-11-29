import sqlite3
import pandas as pd
from typing import List, Optional
from src.domain.entities import Pesquisa


class PesquisaRepository:
    'Gerencia a persistência das entidades Pesquisa no banco de dados SQLite.'

    def __init__(self, db_name='dados_ong_ibis.db'):
        self.db_name = db_name

    def _get_connection(self):
        'Abre uma conexão com o banco e garante que a estrutura está atualizada.'
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        self._garantir_tabela(cursor)
        self._migrar(cursor)
        conn.commit()
        return conn

    def _garantir_tabela(self, cursor):

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS pesquisas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_evento TEXT NOT NULL,
                faixa_etaria TEXT NOT NULL,
                mora_no_bairro INTEGER NOT NULL,
                atividade_favorita TEXT NOT NULL,
                melhoria_sugerida TEXT NOT NULL,
                frequencia TEXT NOT NULL,
                nota_nps INTEGER NOT NULL,
                data_registro TEXT NOT NULL
            )
        ''')

    def _migrar(self, cursor):
        'Extensão II: adiciona colunas novas sem apagar os dados existentes.'
        # Pergunta ao SQLite quais colunas a tabela já tem
        cursor.execute("PRAGMA table_info(pesquisas)")
        colunas = [linha[1] for linha in cursor.fetchall()]

        # Se a coluna is_teste não existir, cria com valor 0 (real) para os registros antigos
        if 'is_teste' not in colunas:
            cursor.execute(
                "ALTER TABLE pesquisas ADD COLUMN is_teste INTEGER NOT NULL DEFAULT 0")

    def salvar(self, pesquisa: Pesquisa):
        'Salva uma entidade Pesquisa no banco de dados.'
        pesquisa.validar()

        conn = self._get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO pesquisas (
                nome_evento,
                faixa_etaria,
                mora_no_bairro,
                atividade_favorita,
                melhoria_sugerida,
                frequencia,
                nota_nps,
                data_registro,
                is_teste
             ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''',
                       (
                           pesquisa.nome_evento,
                           pesquisa.faixa_etaria,
                           pesquisa.mora_no_bairro,
                           pesquisa.atividade_favorita,
                           pesquisa.melhoria_sugerida,
                           pesquisa.frequencia,
                           pesquisa.nota_nps,
                           pesquisa.data_registro,
                           int(pesquisa.is_teste)  # Converte bool para int
                       )
                       )
        conn.commit()
        conn.close()

    def buscar_todos(self, incluir_testes: bool = False, nome_evento: Optional[str] = None) -> pd.DataFrame:
        '''Busca as pesquisas no BD e retorna um DataFrame do Pandas.
        Extensão II: por padrão, os dados de teste ficam de fora.
        Se nome_evento for informado, traz só as pesquisas daquele evento.'''
        sql = "SELECT * FROM pesquisas WHERE 1 = 1"
        parametros = []
        if not incluir_testes:
            sql += " AND is_teste = 0"
        if nome_evento:
            sql += " AND nome_evento = ?"
            parametros.append(nome_evento)

        conn = self._get_connection()
        df = pd.read_sql_query(sql, conn, params=parametros)
        conn.close()
        return df

    def listar_eventos(self, incluir_testes: bool = False) -> List[str]:
        '''Lista os nomes dos eventos, do mais antigo para o mais recente.
        Extensão II: por padrão, eventos com dados de teste ficam de fora.'''
        sql = "SELECT nome_evento FROM pesquisas WHERE nome_evento IS NOT NULL"
        if not incluir_testes:
            sql += " AND is_teste = 0"
        sql += " GROUP BY nome_evento ORDER BY MIN(data_registro)"

        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(sql)
        eventos = [linha[0] for linha in cursor.fetchall()]
        conn.close()
        return eventos
