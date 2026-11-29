import os
import unittest

from src.domain.entities import Orcamento
from src.infra.orcamento_repository import OrcamentoRepository


class TestOrcamentoRepository(unittest.TestCase):
    'Extensao II: Testa a persistência de orçamentos no banco de dados SQLite.'

    def setUp(self):
        'Usa um banco temporário, para não mexer no banco real.'
        self.db_temp = 'test_orcamentos_temp.db'
        self.repo = OrcamentoRepository(db_name=self.db_temp)

    def tearDown(self):
        'Apaga o banco temporário no final de cada teste.'
        if os.path.exists(self.db_temp):
            os.remove(self.db_temp)

    def _orcamento(self, **mudancas):
        'Cria um orçamento válido; os parâmetros trocam só o necessário.'
        dados = dict(
            fornecedor="Curiango Lanches",
            item="Pastel (unidade)",
            preco_unitario=7.50,
            frete=15.00,
            prazo_entrega_dias=1,
            quantidade_minima=15,
            aceita_retirada=True
        )
        dados.update(mudancas)
        return Orcamento(**dados)

    def test_banco_vazio(self):
        'Sem orçamentos, as buscas voltam vazias e não quebram.'
        self.assertTrue(self.repo.buscar_todos().empty)
        self.assertEqual(self.repo.buscar_por_item("Pastel (unidade)"), [])

    def test_salvar_e_buscar_todos(self):
        'Caminho feliz: o orçamento salvo aparece na busca.'
        self.repo.salvar(self._orcamento())

        df = self.repo.buscar_todos()

        self.assertEqual(len(df), 1)
        self.assertEqual(df.iloc[0]['fornecedor'], "Curiango Lanches")
        self.assertEqual(df.iloc[0]['preco_unitario'], 7.50)

    def test_salvar_orcamento_invalido_nao_grava(self):
        'Um orçamento inválido gera erro e não entra no banco.'
        with self.assertRaises(ValueError):
            self.repo.salvar(self._orcamento(preco_unitario=0))
            self.assertTrue(self.repo.buscar_todos().empty)

    def test_buscar_por_item_filtra_e_devolve_entidades(self):
        'A busca por item traz só aquele item, já como Orcamento.'
        self.repo.salvar(self._orcamento(fornecedor="Curiango Lanches"))
        self.repo.salvar(self._orcamento(
            fornecedor="Padaria Timirim", preco_unitario=7.00, frete=10.00))
        self.repo.salvar(self._orcamento(
            item="Bolo (fatia)", preco_unitario=6.50))

        pasteis = self.repo.buscar_por_item("Pastel (unidade)")

        self.assertEqual(len(pasteis), 2)
        self.assertIsInstance(pasteis[0], Orcamento)
        fornecedores = [o.fornecedor for o in pasteis]
        self.assertIn("Padaria Timirim", fornecedores)

    def test_aceita_retirada_volta_como_booleano(self):
        'No banco é 0 ou 1, mas a entidade recebe True ou False.'
        self.repo.salvar(self._orcamento(
            fornecedor="Stillo Distribuidora", aceita_retirada=False))

        orcamento = self.repo.buscar_por_item("Pastel (unidade)")[0]

        self.assertIs(orcamento.aceita_retirada, False)

    def test_excluir(self):
        'Um lançamento errado pode ser removido.'
        self.repo.salvar(self._orcamento())
        id_salvo = int(self.repo.buscar_todos().iloc[0]['id'])

        self.repo.excluir(id_salvo)

        self.assertTrue(self.repo.buscar_todos().empty)
