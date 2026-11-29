import csv

from src.domain.entities import Pesquisa

# O formulário responde "Sim" ou "Não"; a entidade espera True ou False.
# Qualquer outro valor vira None, e a validação da entidade recusa.
MAPA_MORA_NO_BAIRRO = {"Sim": True, "Não": False}


def importar_pesquisas_csv(caminho_csv, repositorio) -> int:
    '''Extensão II: importa as respostas reais do formulário (uma linha por pessoa).
    - Cada linha passa pela validação da entidade Pesquisa antes de ser gravada.
    - A data de registro é a data do evento, não a data da importação.
    - Eventos que já estão no banco são ignorados, para não duplicar dados.
    Retorna a quantidade de pesquisas importadas.'''
    eventos_existentes = repositorio.listar_eventos()
    importadas = 0

    with open(caminho_csv, encoding='utf-8') as arquivo:
        leitor = csv.DictReader(arquivo)
        for linha in leitor:
            if linha['nome_evento'] in eventos_existentes:
                continue

            pesquisa = Pesquisa(
                nome_evento=linha['nome_evento'],
                faixa_etaria=linha['faixa_etaria'],
                mora_no_bairro=MAPA_MORA_NO_BAIRRO.get(
                    linha['mora_no_bairro']),
                atividade_favorita=linha['atividade_favorita'],
                melhoria_sugerida=linha['melhoria_sugerida'],
                frequencia=linha['frequencia'],
                nota_nps=int(linha['nota_nps']),
                data_registro=linha['data_evento']
            )
            repositorio.salvar(pesquisa)
            importadas += 1

    return importadas
