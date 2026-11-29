import csv
import os
import unittest

from src.infra.importador import importar_pesquisas_csv
from src.infra.repository import PesquisaRepository

CABECALHO = ['nome_evento', 'data_evento', 'faixa_etaria', 'mora_no_bairro',
             'atividade_favorita', 'melhoria_sugerida', 'frequencia', 'nota_nps']


class TestImportador(unittest.TestCase):
    'Extensão II: importação das respostas reais do formulário.'

    def setUp(self):
        self.db_temp = 'test_importador_temp.db'
        self.csv_temp = 'test_importador_temp.csv'
        self.repo = PesquisaRepository(db_name=self.db_temp)

    def tearDown(self):
        for arquivo in (self.db_temp, self.csv_temp):
            if os.path.exists(arquivo):
                os.remove(arquivo)

    def _criar_csv(self, linhas):
        'Escreve um CSV pequeno no mesmo formato do arquivo real.'
        with open(self.csv_temp, 'w', newline='', encoding='utf-8') as arquivo:
            escritor = csv.writer(arquivo)
            escritor.writerow(CABECALHO)
            escritor.writerows(linhas)

    def test_importa_respostas_com_data_do_evento(self):
        'Caminho feliz: cada linha vira uma pesquisa, com a data do evento.'
        self._criar_csv([
            ['Evento A', '2026-01-17', 'Até 12 anos', 'Sim',
                'Dança', 'Materiais', 'Primeira vez', '9'],
            ['Evento A', '2026-01-17', '13 a 17 anos', 'Não',
                'Brincadeiras', 'Materiais', 'Venho em todos', '10'],
            ['Evento B', '2026-04-04', 'Acima de 25 anos', 'Sim',
                'Dança', 'Materiais', 'Venho às vezes', '8'],
        ])

        total = importar_pesquisas_csv(self.csv_temp, self.repo)

        df = self.repo.buscar_todos()
        self.assertEqual(total, 3)
        self.assertEqual(len(df), 3)
        self.assertEqual(
            df[df['nome_evento'] == 'Evento B'].iloc[0]['data_registro'], '2026-04-04')
        self.assertEqual(df['mora_no_bairro'].sum(), 2)  # duas respostas "Sim"

    def test_nao_duplica_ao_importar_duas_vezes(self):
        'Rodar a importação de novo não grava as mesmas respostas outra vez.'
        self._criar_csv([
            ['Evento A', '2026-01-17', 'Até 12 anos', 'Sim',
                'Dança', 'Materiais', 'Primeira vez', '9'],
        ])

        primeira = importar_pesquisas_csv(self.csv_temp, self.repo)
        segunda = importar_pesquisas_csv(self.csv_temp, self.repo)

        self.assertEqual(primeira, 1)
        self.assertEqual(segunda, 0)
        self.assertEqual(len(self.repo.buscar_todos()), 1)

    def test_linha_invalida_e_recusada(self):
        'Uma resposta inválida é barrada pela validação da entidade.'
        self._criar_csv([
            ['Evento A', '2026-01-17', 'Até 12 anos', 'Talvez',
                'Dança', 'Materiais', 'Primeira vez', '9'],
        ])

        with self.assertRaises(ValueError):
            importar_pesquisas_csv(self.csv_temp, self.repo)
