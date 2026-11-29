import unittest
import os
import sqlite3
from src.domain.entities import Pesquisa
from src.infra.repository import PesquisaRepository


class TestPesquisaRepository(unittest.TestCase):

    def setUp(self):
        'memory: Cria um repositório temporário em memória para testes.'
        self.db_temp = 'test_banco_temp.db'
        self.repo = PesquisaRepository(db_name=self.db_temp)

    def tearDown(self):
        'Remove o banco de dados temporário após os testes.'
        if os.path.exists(self.db_temp):
            os.remove(self.db_temp)

    def test_salvar_pesquisa_valida(self):
        'Caminho feliz: salvar uma pesquisa válida no banco de dados.'
        pesquisa = Pesquisa(
            nome_evento="Evento Teste",
            faixa_etaria="18 a 25 anos",
            mora_no_bairro=True,
            atividade_favorita="Pintura de Rosto",
            melhoria_sugerida="Materiais",
            frequencia="Venho às vezes",
            nota_nps=8
        )
        self.repo.salvar(pesquisa)

        df = self.repo.buscar_todos()

        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]['nome_evento'], "Evento Teste")
        self.assertEqual(df.iloc[0]['nota_nps'], 8)

    def test_listar_eventos_unicos(self):
        'Caminho feliz: listar eventos únicos do banco de dados.'
        pesquisas = [
            Pesquisa(
                nome_evento="Evento Teste A",
                faixa_etaria="Até 12 anos",
                mora_no_bairro=True,
                atividade_favorita="Futebol / Futsal",
                melhoria_sugerida="Nada, está tudo ótimo",
                frequencia="Venho em todos",
                nota_nps=9
            ),
            Pesquisa(
                nome_evento="Evento Teste B",
                faixa_etaria="13 a 17 anos",
                mora_no_bairro=False,
                atividade_favorita="Brincadeiras",
                melhoria_sugerida="Lanche",
                frequencia="Venho às vezes",
                nota_nps=7
            ),
            Pesquisa(
                nome_evento="Evento Teste A",
                faixa_etaria="18 a 25 anos",
                mora_no_bairro=True,
                atividade_favorita="Dança",
                melhoria_sugerida="Mais atividades",
                frequencia="Venho em todos",
                nota_nps=10
            )
        ]
        for p in pesquisas:
            self.repo.salvar(p)

        lista = self.repo.listar_eventos()

        self.assertEqual(len(lista), 2)
        self.assertIn("Evento Teste A", lista)
        self.assertIn("Evento Teste B", lista)

    def test_buscar_todas_banco_vazio(self):
        'Testa se o sistema lida bem quando não tem nada no banco'
        df = self.repo.buscar_todos()
        self.assertTrue(df.empty)  # Tem que retornar vazio, não pode dar erro

    def test_migracao_banco_antigo_preserva_dados(self):
        'Extensão II: banco da Extensão I ganha a coluna is_teste sem perder registros.'
        # Cria um banco no formato antigo (sem is_teste), igual ao instalado na ONG
        conn = sqlite3.connect(self.db_temp)
        conn.execute('''
            CREATE TABLE pesquisas (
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
        conn.execute('''
            INSERT INTO pesquisas VALUES
            (NULL, 'Evento Antigo', 'Até 12 anos', 1, 'Dança', 'Materiais', 'Primeira vez', 8, '2025-11-14')
        ''')
        conn.commit()
        conn.close()

        # Abre com o código novo: a migração deve rodar sozinha
        df = self.repo.buscar_todos()

        # o registro antigo continua lá
        self.assertEqual(len(df), 1)
        self.assertIn('is_teste', df.columns)        # a coluna nova foi criada
        # o registro antigo é considerado real
        self.assertEqual(df.iloc[0]['is_teste'], 0)

    def test_listar_eventos_banco_vazio(self):
        'Extensão II: listar eventos não quebra quando o banco ainda está vazio.'
        lista = self.repo.listar_eventos()
        self.assertEqual(lista, [])

    def test_salvar_grava_is_teste(self):
        'Extensão II: o valor de is_teste é gravado no banco (0 = real, 1 = teste).'
        pesquisa_real = Pesquisa(
            nome_evento="Evento Real",
            faixa_etaria="Até 12 anos",
            mora_no_bairro=True,
            atividade_favorita="Dança",
            melhoria_sugerida="Materiais",
            frequencia="Primeira vez",
            nota_nps=9
        )
        pesquisa_fake = Pesquisa(
            nome_evento="Evento Fake",
            faixa_etaria="Até 12 anos",
            mora_no_bairro=True,
            atividade_favorita="Dança",
            melhoria_sugerida="Materiais",
            frequencia="Primeira vez",
            nota_nps=9,
            is_teste=True
        )
        self.repo.salvar(pesquisa_real)
        self.repo.salvar(pesquisa_fake)

        # Inclui os registros de teste para conferência
        df = self.repo.buscar_todos(incluir_testes=True)

        # Procura cada registro pelo nome do evento e confere o is_teste
        real = df[df['nome_evento'] == "Evento Real"].iloc[0]
        fake = df[df['nome_evento'] == "Evento Fake"].iloc[0]
        self.assertEqual(real['is_teste'], 0)
        self.assertEqual(fake['is_teste'], 1)

    def test_buscar_todos_ignora_dados_de_teste(self):
        'Extensão II: por padrão, a busca traz só os dados reais.'
        pesquisa_real = Pesquisa(
            nome_evento="Evento Real",
            faixa_etaria="Até 12 anos",
            mora_no_bairro=True,
            atividade_favorita="Dança",
            melhoria_sugerida="Materiais",
            frequencia="Primeira vez",
            nota_nps=9
        )
        pesquisa_fake = Pesquisa(
            nome_evento="Evento Fake",
            faixa_etaria="Até 12 anos",
            mora_no_bairro=True,
            atividade_favorita="Dança",
            melhoria_sugerida="Materiais",
            frequencia="Primeira vez",
            nota_nps=9,
            is_teste=True
        )
        self.repo.salvar(pesquisa_real)
        self.repo.salvar(pesquisa_fake)

        self.assertEqual(len(self.repo.buscar_todos()),
                         1)                     # só o real
        self.assertEqual(len(self.repo.buscar_todos(
            incluir_testes=True)), 2)  # os dois

    def _pesquisa(self, **mudancas):
        'Cria uma pesquisa válida; os parâmetros trocam só o necessário.'
        dados = dict(
            nome_evento="Evento A",
            faixa_etaria="Até 12 anos",
            mora_no_bairro=True,
            atividade_favorita="Dança",
            melhoria_sugerida="Materiais",
            frequencia="Primeira vez",
            nota_nps=9
        )
        dados.update(mudancas)
        return Pesquisa(**dados)

    def test_buscar_todos_filtra_por_evento(self):
        'Extensão II: com nome_evento, a busca traz só aquele evento.'
        self.repo.salvar(self._pesquisa(nome_evento="Evento A"))
        self.repo.salvar(self._pesquisa(nome_evento="Evento B"))
        self.repo.salvar(self._pesquisa(nome_evento="Evento B"))

        self.assertEqual(len(self.repo.buscar_todos(nome_evento="Evento B")), 2)
        self.assertEqual(len(self.repo.buscar_todos()), 3)  # sem filtro, traz todos

    def test_listar_eventos_em_ordem_e_sem_testes(self):
        'Extensão II: eventos em ordem de data; eventos de teste ficam de fora.'
        self.repo.salvar(self._pesquisa(nome_evento="Páscoa", data_registro="2026-04-04"))
        self.repo.salvar(self._pesquisa(nome_evento="Férias", data_registro="2026-01-17"))
        self.repo.salvar(self._pesquisa(nome_evento="Evento Fake", is_teste=True))

        self.assertEqual(self.repo.listar_eventos(), ["Férias", "Páscoa"])
        self.assertIn("Evento Fake", self.repo.listar_eventos(incluir_testes=True))
