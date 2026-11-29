import unittest
from src.domain.entities import Pesquisa, Orcamento


class TestPesquisaDomain(unittest.TestCase):

    def test_criacao_pesquisa_valida(self):
        'Caminho feliz: criação de uma pesquisa válida.'
        pesquisa = Pesquisa(
            nome_evento="Futebol de Rua",
            faixa_etaria="Até 12 anos",
            mora_no_bairro=True,
            atividade_favorita="Futebol / Futsal",
            melhoria_sugerida="Nada, está tudo ótimo",
            frequencia="Venho em todos",
            nota_nps=9
        )
        'Se validar() não levantar exceção, o teste passa.'
        try:
            pesquisa.validar()
        except ValueError as e:
            self.fail(f"Validação falhou inesperadamente: {e}")

    def test_pesquisa_nome_evento_vazio(self):
        'Caminho Error: nome do evento ausente.'
        pesquisa = Pesquisa(
            nome_evento="",  # Nome do evento vazio
            faixa_etaria="18 a 25 anos",
            mora_no_bairro=True,
            atividade_favorita="Dança",
            melhoria_sugerida="Nada, está tudo ótimo",
            frequencia="Venho em todos",
            nota_nps=10
        )
        with self.assertRaises(ValueError) as context:
            pesquisa.validar()
        self.assertIn("O nome do Evento é obrigatório.",
                      str(context.exception))

    def test_erro_campos_obrigatorios_vazios(self):
        'Caminho Error: campos obrigatórios vazios.'
        pesquisa = Pesquisa(
            nome_evento="Futebol de Rua",
            faixa_etaria="",  # Faixa etária vazia
            mora_no_bairro=False,
            atividade_favorita="",  # Atividade favorita vazia
            melhoria_sugerida="Materiais",
            frequencia="Venho às vezes",
            nota_nps=8
        )
        with self.assertRaises(ValueError) as context:
            pesquisa.validar()
        self.assertIn("Campos obrigatórios (Faixa Etária ou Atividade Favorita) estão vazios.", str(
            context.exception))

    def test_erro_bairro_tipo_invalido(self):
        'Caminho Error: valor inválido para mora_no_bairro.'
        pesquisa = Pesquisa(
            nome_evento="Futebol de Rua",
            faixa_etaria="13 a 17 anos",
            mora_no_bairro="",  # mora_no_bairro vazio
            atividade_favorita="Brincadeiras",
            melhoria_sugerida="Lanche",
            frequencia="Venho em todos",
            nota_nps=8
        )
        with self.assertRaises(ValueError) as context:
            pesquisa.validar()
        self.assertIn("O campo 'Mora no Bairro' deve ser respondido com Sim ou Não.", str(
            context.exception))

    def test_nps_fora_intervalo(self):
        'Caminho Error: nota NPS fora do intervalo permitido.'
        pesquisa = Pesquisa(
            nome_evento="Futebol de Rua",
            faixa_etaria="Até 12 anos",
            mora_no_bairro=True,
            atividade_favorita="Futebol / Futsal",
            melhoria_sugerida="Organização / Horário",
            frequencia="Venho às vezes",
            nota_nps=15  # Nota NPS inválida
        )
        with self.assertRaises(ValueError) as context:
            pesquisa.validar()
        self.assertIn("A nota NPS deve estar entre 0 e 10.",
                      str(context.exception))

    def test_pesquisa_real_por_padrao(self):
        'Extensão II: sem informar is_teste, a pesquisa deve ser real (is_teste=False).'
        pesquisa = Pesquisa(
            nome_evento="Futebol de Rua",
            faixa_etaria="Até 12 anos",
            mora_no_bairro=True,
            atividade_favorita="Dança",
            melhoria_sugerida="Materiais",
            frequencia="Primeira vez",
            nota_nps=9
        )
        self.assertFalse(pesquisa.is_teste)

    def test_pesquisa_marcada_como_teste(self):
        'Extensão II: a pesquisa pode ser marcada como dado de teste.'
        pesquisa = Pesquisa(
            nome_evento="Futebol de Rua",
            faixa_etaria="Até 12 anos",
            mora_no_bairro=True,
            atividade_favorita="Dança",
            melhoria_sugerida="Materiais",
            frequencia="Primeira vez",
            nota_nps=9,
            is_teste=True
        )
        self.assertTrue(pesquisa.is_teste)

    def test_erro_frequencia_ou_melhoria_vazias(self):
        'Caminho Error: campos obrigatórios (frequência ou melhoria) vazios.'
        pesquisa = Pesquisa(
            nome_evento="Futebol de Rua",
            faixa_etaria="Até 12 anos",
            mora_no_bairro=True,
            atividade_favorita="Dança",
            melhoria_sugerida="",  # Melhoria vazia
            frequencia="",  # Frequência vazia
            nota_nps=7
        )
        with self.assertRaises(ValueError) as context:
            pesquisa.validar()
        self.assertIn("Campos obrigatórios (Frequência ou Melhoria Sugerida) estão vazios.", str(
            context.exception))

    def test_erro_nps_nao_inteiro(self):
        'Caminho Error: nota NPS não é um número inteiro.'
        pesquisa = Pesquisa(
            nome_evento="Futebol de Rua",
            faixa_etaria="Até 12 anos",
            mora_no_bairro=True,
            atividade_favorita="Dança",
            melhoria_sugerida="Materiais",
            frequencia="Primeira vez",
            nota_nps=7.5  # Nota NPS não é inteiro
        )
        with self.assertRaises(ValueError) as context:
            pesquisa.validar()
        self.assertIn("A nota NPS deve ser um número inteiro.",
                      str(context.exception))


class TestOrcamentoDomain(unittest.TestCase):
    'Extensão II: regras de negócio do Orçamento.'

    def _orcamento_valido(self, **mudancas):
        'Cria um orçamento válido; os parâmetros trocam só o que o teste quer quebrar.'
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

    def test_orcamento_valido(self):
        'Caminho feliz: orçamento completo não levanta erro.'
        try:
            self._orcamento_valido().validar()
        except ValueError as e:
            self.fail(f"Validação falhou inesperadamente: {e}")

    def test_valores_padrao(self):
        'Sem informar, não há quantidade mínima e a retirada é aceita.'
        orcamento = Orcamento(fornecedor="Artes Papelaria", item="Pincel (pacote 4 un.)",
                              preco_unitario=15.90, frete=0, prazo_entrega_dias=0)
        orcamento.validar()
        self.assertEqual(orcamento.quantidade_minima, 0)
        self.assertTrue(orcamento.aceita_retirada)

    def test_erro_fornecedor_vazio(self):
        with self.assertRaises(ValueError) as context:
            self._orcamento_valido(fornecedor="").validar()
        self.assertIn("fornecedor é obrigatório", str(context.exception))

    def test_erro_item_vazio(self):
        with self.assertRaises(ValueError) as context:
            self._orcamento_valido(item="").validar()
        self.assertIn("item é obrigatório", str(context.exception))

    def test_erro_preco_zero(self):
        with self.assertRaises(ValueError) as context:
            self._orcamento_valido(preco_unitario=0).validar()
        self.assertIn("preço unitário deve ser maior que zero",
                      str(context.exception))

    def test_erro_preco_texto(self):
        with self.assertRaises(ValueError) as context:
            self._orcamento_valido(preco_unitario="7,50").validar()
        self.assertIn("preço unitário deve ser maior que zero",
                      str(context.exception))

    def test_erro_frete_negativo(self):
        with self.assertRaises(ValueError) as context:
            self._orcamento_valido(frete=-1).validar()
        self.assertIn("frete deve ser zero ou maior", str(context.exception))

    def test_erro_prazo_negativo(self):
        with self.assertRaises(ValueError) as context:
            self._orcamento_valido(prazo_entrega_dias=-1).validar()
        self.assertIn("prazo de entrega", str(context.exception))

    def test_erro_quantidade_minima_negativa(self):
        with self.assertRaises(ValueError) as context:
            self._orcamento_valido(quantidade_minima=-1).validar()
        self.assertIn("quantidade mínima", str(context.exception))

    def test_erro_aceita_retirada_invalido(self):
        with self.assertRaises(ValueError) as context:
            self._orcamento_valido(aceita_retirada="Sim").validar()
        self.assertIn("Aceita retirada", str(context.exception))
