'''Testes das regras de compra: previsão, comparação, farol, plano e mapa de preços.'''
import unittest

from src.domain.compras import (FAROL_LARANJA, FAROL_VERDE, FAROL_VERMELHO, comparar_orcamentos,
                                comparar_todos_itens, montar_plano_compras, percentual_acima_do_melhor,
                                prever_quantidade)
from src.domain.entities import Orcamento


class TestPrevisao(unittest.TestCase):
    'Extensão II: previsão de quantidade com o consumo de referência da ONG.'

    def test_publico_de_referencia_devolve_a_referencia(self):
        'Para 55 pessoas, a previsão é o consumo informado pela ONG.'
        self.assertEqual(prever_quantidade("Pastel (unidade)", 55), 40)

    def test_previsao_proporcional_ao_publico(self):
        'O dobro de pessoas, o dobro de itens.'
        self.assertEqual(prever_quantidade("Pastel (unidade)", 110), 80)

    def test_previsao_arredonda_para_cima(self):
        'Para 30 pessoas: 40 x 30 / 55 = 21,8 -> 22 pastéis (não pode faltar).'
        self.assertEqual(prever_quantidade("Pastel (unidade)", 30), 22)

    def test_item_reutilizavel_nao_escala(self):
        'Bolas e coletes não dependem do tamanho do público.'
        self.assertEqual(prever_quantidade(
            "Colete esportivo (unidade)", 110), 14)

    def test_erro_item_sem_referencia(self):
        'Se o item não tem consumo de referência, lança um erro.'
        with self.assertRaises(ValueError) as context:
            prever_quantidade("Sanduíche natural (unidade)", 55)
        self.assertIn("Não há consumo de referência", str(context.exception))

    def test_erro_publico_invalido(self):
        'Se o público for inválido, lança um erro.'
        with self.assertRaises(ValueError) as context:
            prever_quantidade("Pastel (unidade)", 0)
        self.assertIn("público esperado", str(context.exception))


class TestComparador(unittest.TestCase):
    'Extensão II: comparação de orçamentos com os dados reais de pastel.'

    def setUp(self):
        'Orçamentos reais de pastel enviados pela ONG.'
        self.curiango = Orcamento(fornecedor="Curiango Lanches", item="Pastel (unidade)",
                                  preco_unitario=7.50, frete=15.00, prazo_entrega_dias=1,
                                  quantidade_minima=15, aceita_retirada=True)
        self.timirim = Orcamento(fornecedor="Padaria Timirim", item="Pastel (unidade)",
                                 preco_unitario=7.00, frete=10.00, prazo_entrega_dias=1,
                                 quantidade_minima=15, aceita_retirada=True)
        self.estacao = Orcamento(fornecedor="Estação do Pão", item="Pastel (unidade)",
                                 preco_unitario=8.00, frete=0.00, prazo_entrega_dias=2,
                                 quantidade_minima=0, aceita_retirada=True)
        self.orcamentos = [self.curiango, self.timirim, self.estacao]

    def test_menor_custo_total_vence_com_retirada(self):
        '40 pastéis retirando: Timirim R$ 280, Curiango R$ 300, Estação R$ 320.'
        resultado = comparar_orcamentos(
            self.orcamentos, quantidade=40, dias_ate_evento=14)

        self.assertEqual(resultado[0].orcamento.fornecedor, "Padaria Timirim")
        self.assertEqual(resultado[0].custo_total, 280.00)
        self.assertEqual([r.custo_total for r in resultado],
                         [280.00, 300.00, 320.00])

    def test_frete_entra_quando_nao_retira(self):
        'Com entrega, o frete soma ao custo: Timirim 280 + 10 = R$ 290.'
        resultado = comparar_orcamentos(
            self.orcamentos, quantidade=40, dias_ate_evento=14, retirar=False)

        self.assertEqual(resultado[0].custo_total, 290.00)
        self.assertEqual(resultado[0].frete_aplicado, 10.00)

    def test_fornecedor_que_so_entrega_cobra_frete_mesmo_retirando(self):
        'Se o fornecedor não aceita retirada, o frete é cobrado e há um aviso.'
        so_entrega = Orcamento(fornecedor="Stillo Distribuidora", item="Pastel (unidade)",
                               preco_unitario=7.00, frete=15.00, prazo_entrega_dias=1,
                               aceita_retirada=False)

        resultado = comparar_orcamentos(
            [so_entrega], quantidade=40, dias_ate_evento=14)

        self.assertEqual(resultado[0].custo_total, 295.00)
        self.assertIn("não aceita retirada", resultado[0].observacoes[0])

    def test_quantidade_ajustada_ao_minimo(self):
        'Pedindo 10, mas com mínimo de 15, compra-se 15.'
        resultado = comparar_orcamentos(
            [self.timirim], quantidade=10, dias_ate_evento=14)

        self.assertEqual(resultado[0].quantidade_compra, 15)
        self.assertEqual(resultado[0].custo_total, 105.00)
        self.assertIn("mínimo do fornecedor", resultado[0].observacoes[0])

    def test_quem_nao_atende_prazo_vai_para_o_fim(self):
        'Com 1 dia até o evento, a Estação (2 dias) fica por último, mesmo sem frete.'
        resultado = comparar_orcamentos(
            self.orcamentos, quantidade=40, dias_ate_evento=1)

        self.assertEqual(resultado[-1].orcamento.fornecedor, "Estação do Pão")
        self.assertFalse(resultado[-1].atende_prazo)
        self.assertTrue(resultado[0].atende_prazo)

    def test_lista_vazia(self):
        'Sem orçamentos, o resultado é uma lista vazia.'
        self.assertEqual(comparar_orcamentos(
            [], quantidade=40, dias_ate_evento=14), [])

    def test_erro_quantidade_invalida(self):
        'Se a quantidade for inválida, lança um erro.'
        with self.assertRaises(ValueError) as context:
            comparar_orcamentos(
                self.orcamentos, quantidade=0, dias_ate_evento=14)
        self.assertIn("quantidade", str(context.exception))

    def test_erro_dias_invalidos(self):
        'Se os dias até o evento forem inválidos, lança um erro.'
        with self.assertRaises(ValueError) as context:
            comparar_orcamentos(
                self.orcamentos, quantidade=40, dias_ate_evento=-1)
        self.assertIn("dias até o evento", str(context.exception))


class TestPlanoCompras(unittest.TestCase):
    'Extensão II: plano de compras de um evento inteiro.'

    def setUp(self):
        'Orçamentos reais de pastel e bolo (Curiango x Timirim).'
        self.orcamentos_por_item = {
            "Pastel (unidade)": [
                Orcamento(fornecedor="Curiango Lanches", item="Pastel (unidade)", preco_unitario=7.50,
                          frete=15.00, prazo_entrega_dias=1, quantidade_minima=15),
                Orcamento(fornecedor="Padaria Timirim", item="Pastel (unidade)", preco_unitario=7.00,
                          frete=10.00, prazo_entrega_dias=1, quantidade_minima=15),
            ],
            "Bolo (fatia)": [
                Orcamento(fornecedor="Curiango Lanches", item="Bolo (fatia)", preco_unitario=6.50,
                          frete=15.00, prazo_entrega_dias=1),
                Orcamento(fornecedor="Padaria Timirim", item="Bolo (fatia)", preco_unitario=6.00,
                          frete=10.00, prazo_entrega_dias=1),
            ],
            "Sanduíche natural (unidade)": [
                Orcamento(fornecedor="Curiango Lanches", item="Sanduíche natural (unidade)",
                          preco_unitario=9.50, frete=15.00, prazo_entrega_dias=1),
            ],
        }

    def test_plano_escolhe_o_melhor_de_cada_item(self):
        'Para 55 pessoas: 40 pastéis e 40 bolos na Timirim = R$ 280 + R$ 240.'
        plano = montar_plano_compras(
            self.orcamentos_por_item, publico_esperado=55, dias_ate_evento=14)

        # sanduíche fica de fora: não tem consumo de referência
        self.assertEqual(len(plano), 2)
        self.assertEqual([r.orcamento.fornecedor for r in plano], [
                         "Padaria Timirim", "Padaria Timirim"])
        self.assertEqual(sum(r.custo_total for r in plano), 520.00)

    def test_plano_sem_orcamentos_fica_vazio(self):
        'Sem orçamentos cadastrados, o plano fica vazio.'
        self.assertEqual(montar_plano_compras(
            {}, publico_esperado=55, dias_ate_evento=14), [])


class TestFarol(unittest.TestCase):
    'Extensão II: farol da decisão de compra (verde, laranja e vermelho).'

    def setUp(self):
        self.orcamentos = [
            Orcamento(fornecedor="Curiango Lanches", item="Pastel (unidade)", preco_unitario=7.50,
                      frete=15.00, prazo_entrega_dias=1, quantidade_minima=15),
            Orcamento(fornecedor="Padaria Timirim", item="Pastel (unidade)", preco_unitario=7.00,
                      frete=10.00, prazo_entrega_dias=1, quantidade_minima=15),
            Orcamento(fornecedor="Estação do Pão", item="Pastel (unidade)", preco_unitario=8.00,
                      frete=0.00, prazo_entrega_dias=2),
        ]

    def test_melhor_verde_e_demais_laranja_com_diferenca(self):
        'Timirim verde; Curiango +R$ 20 e Estação +R$ 40 em laranja.'
        resultado = comparar_orcamentos(
            self.orcamentos, quantidade=40, dias_ate_evento=14)

        self.assertEqual([r.farol for r in resultado], [
                         FAROL_VERDE, FAROL_LARANJA, FAROL_LARANJA])
        self.assertEqual([r.diferenca_melhor for r in resultado], [
                         0.0, 20.00, 40.00])

    def test_fora_do_prazo_fica_vermelho(self):
        'Com 1 dia até o evento, a Estação (2 dias) fica vermelha.'
        resultado = comparar_orcamentos(
            self.orcamentos, quantidade=40, dias_ate_evento=1)

        self.assertEqual(resultado[-1].orcamento.fornecedor, "Estação do Pão")
        self.assertEqual(resultado[-1].farol, FAROL_VERMELHO)

    def test_ninguem_atende_o_prazo(self):
        'Se ninguém entrega a tempo, não há verde: todos ficam vermelhos.'
        resultado = comparar_orcamentos(
            self.orcamentos, quantidade=40, dias_ate_evento=0)

        self.assertTrue(all(r.farol == FAROL_VERMELHO for r in resultado))

    def test_comparar_todos_itens_mostra_itens_sem_orcamento(self):
        'Itens do consumo de referência sem orçamento aparecem com lista vazia.'
        comparacoes = comparar_todos_itens({"Pastel (unidade)": self.orcamentos},
                                           publico_esperado=55, dias_ate_evento=14)

        self.assertEqual(len(comparacoes["Pastel (unidade)"]), 3)
        self.assertEqual(comparacoes["Bolo (fatia)"], [])


class TestMapaDeCalor(unittest.TestCase):
    'Extensão II: dados do mapa de calor de preços.'

    def setUp(self):
        self.comparacoes = comparar_todos_itens({
            "Pastel (unidade)": [
                Orcamento(fornecedor="Curiango Lanches", item="Pastel (unidade)", preco_unitario=7.50,
                          frete=15.00, prazo_entrega_dias=1),
                Orcamento(fornecedor="Padaria Timirim", item="Pastel (unidade)", preco_unitario=7.00,
                          frete=10.00, prazo_entrega_dias=1),
                Orcamento(fornecedor="Estação do Pão", item="Pastel (unidade)", preco_unitario=8.00,
                          frete=0.00, prazo_entrega_dias=2),
            ]
        }, publico_esperado=55, dias_ate_evento=14)

    def test_percentual_em_relacao_ao_melhor(self):
        '40 pastéis: Timirim R$ 280 (0%), Curiango R$ 300 (+7,14%), Estação R$ 320 (+14,29%).'
        mapa = percentual_acima_do_melhor(self.comparacoes)

        self.assertEqual(mapa["Pastel (unidade)"]["Padaria Timirim"], 0.0)
        self.assertEqual(mapa["Pastel (unidade)"]["Curiango Lanches"], 0.0714)
        self.assertEqual(mapa["Pastel (unidade)"]["Estação do Pão"], 0.1429)

    def test_itens_sem_orcamento_ficam_de_fora(self):
        'Bolo não tem orçamento, então não aparece no mapa.'
        mapa = percentual_acima_do_melhor(self.comparacoes)
        self.assertNotIn("Bolo (fatia)", mapa)

    def test_fornecedor_fora_do_prazo_fica_de_fora(self):
        'Com 1 dia até o evento, a Estação (2 dias) não entra no mapa.'
        comparacoes = comparar_todos_itens({"Pastel (unidade)": [r.orcamento for r in self.comparacoes["Pastel (unidade)"]]},
                                           publico_esperado=55, dias_ate_evento=1)
        mapa = percentual_acima_do_melhor(comparacoes)
        self.assertNotIn("Estação do Pão", mapa["Pastel (unidade)"])
