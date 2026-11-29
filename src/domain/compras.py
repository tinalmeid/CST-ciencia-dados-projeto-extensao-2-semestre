'''Extensão II: regras de compra da ONG (previsão de demanda e comparação de orçamentos).'''
import math
from dataclasses import dataclass, field
from typing import Dict, List

from src.domain.entities import Orcamento

# =========================================================
# Extensão II: regras de compra da ONG
# =========================================================

# Consumo de referência informado pela organização da ONG para um
# evento padrão de 4 horas com 55 pessoas (45 crianças + 10 voluntários).
PUBLICO_REFERENCIA = 55

CONSUMO_REFERENCIA = {
    "Cachorro-quente (unidade)": 40,
    "Pastel (unidade)": 40,
    "Bolo (fatia)": 40,
    "Suco (litro)": 15,
    "Refrigerante (garrafa 2 L)": 5,
    "Água mineral (fardo 12 x 500 ml)": 7,
    "Copo descartável 200 ml (pacote 100)": 2,
    "Tinta guache (pote 250 ml)": 5,
    "Tinta pintura de rosto (kit 6 potes)": 2,
    "Pincel (pacote 4 un.)": 3,
    "Bola de futebol (unidade)": 2,
    "Colete esportivo (unidade)": 14,
}

# Farol da decisão de compra
FAROL_VERDE = "verde"        # melhor opção
FAROL_LARANJA = "laranja"    # atende o prazo, mas é mais caro
FAROL_VERMELHO = "vermelho"  # não entrega a tempo para o evento

# Materiais reutilizáveis: a quantidade não muda com o tamanho do público.
ITENS_REUTILIZAVEIS = {
    "Bola de futebol (unidade)", "Colete esportivo (unidade)"}


def prever_quantidade(item: str, publico_esperado: int) -> int:
    '''Prevê quanto comprar de um item, proporcional ao público esperado.
    Exemplo: 40 pastéis para 55 pessoas -> 80 pastéis para 110 pessoas.
    O resultado é arredondado para cima, para não faltar.'''
    if not isinstance(publico_esperado, int) or publico_esperado <= 0:
        raise ValueError(
            "O público esperado deve ser um número inteiro maior que zero.")

    if item not in CONSUMO_REFERENCIA:
        raise ValueError(f"Não há consumo de referência para o item: {item}.")

    referencia = CONSUMO_REFERENCIA[item]
    if item in ITENS_REUTILIZAVEIS:
        return referencia

    return math.ceil(referencia * publico_esperado / PUBLICO_REFERENCIA)


@dataclass
class ResultadoComparacao:
    'Resultado da análise de um orçamento para uma compra.'
    orcamento: Orcamento
    quantidade_compra: int
    frete_aplicado: float
    custo_total: float
    atende_prazo: bool
    observacoes: List[str] = field(default_factory=list)
    farol: str = ""
    diferenca_melhor: float = 0.0  # quanto custa a mais que a melhor opção


def comparar_orcamentos(orcamentos: List[Orcamento], quantidade: int,
                        dias_ate_evento: int, retirar: bool = True) -> List[ResultadoComparacao]:
    '''Compara os orçamentos de um item e devolve do melhor para o pior.
    - Custo total = preço unitário x quantidade + frete.
    - Se os voluntários vão retirar e o fornecedor aceita, o frete é zero.
    - Se a quantidade não atinge o mínimo do fornecedor, compra-se o mínimo.
    - Quem não entrega a tempo para o evento vai para o fim da lista.'''
    if not isinstance(quantidade, int) or quantidade <= 0:
        raise ValueError(
            "A quantidade deve ser um número inteiro maior que zero.")
    if not isinstance(dias_ate_evento, int) or dias_ate_evento < 0:
        raise ValueError(
            "Os dias até o evento devem ser um número inteiro (zero ou maior).")

    resultados = []
    for orcamento in orcamentos:
        observacoes = []

        quantidade_compra = max(quantidade, orcamento.quantidade_minima)
        if quantidade_compra > quantidade:
            observacoes.append(
                f"Quantidade ajustada ao mínimo do fornecedor ({orcamento.quantidade_minima})")

        if retirar and orcamento.aceita_retirada:
            frete_aplicado = 0.0
        else:
            frete_aplicado = orcamento.frete
            if retirar and orcamento.frete > 0:
                observacoes.append(
                    "Fornecedor não aceita retirada; frete cobrado")

        atende_prazo = orcamento.prazo_entrega_dias <= dias_ate_evento
        if not atende_prazo:
            observacoes.append(
                f"Prazo de {orcamento.prazo_entrega_dias} dia(s) não atende o evento")

        custo_total = round(orcamento.preco_unitario *
                            quantidade_compra + frete_aplicado, 2)

        resultados.append(ResultadoComparacao(
            orcamento=orcamento,
            quantidade_compra=quantidade_compra,
            frete_aplicado=frete_aplicado,
            custo_total=custo_total,
            atende_prazo=atende_prazo,
            observacoes=observacoes
        ))

    # Ordena: primeiro quem atende o prazo, depois pelo menor custo total
    resultados.sort(key=lambda r: (not r.atende_prazo, r.custo_total))
    _aplicar_farol(resultados)
    return resultados


def _aplicar_farol(resultados: List[ResultadoComparacao]):
    'Marca o farol de cada opção (a lista já está ordenada da melhor para a pior).'
    for posicao, resultado in enumerate(resultados):
        if not resultado.atende_prazo:
            resultado.farol = FAROL_VERMELHO
        elif posicao == 0:
            resultado.farol = FAROL_VERDE
        else:
            resultado.farol = FAROL_LARANJA
            resultado.diferenca_melhor = round(
                resultado.custo_total - resultados[0].custo_total, 2)


def comparar_todos_itens(orcamentos_por_item: Dict[str, List[Orcamento]], publico_esperado: int,
                         dias_ate_evento: int, retirar: bool = True) -> Dict[str, List[ResultadoComparacao]]:
    '''Compara todas as opções de cada item com consumo de referência.
    Itens sem orçamento cadastrado ficam com a lista vazia (no farol: cinza, "não se aplica").'''
    comparacoes = {}
    for item in CONSUMO_REFERENCIA:
        orcamentos = orcamentos_por_item.get(item, [])
        if not orcamentos:
            comparacoes[item] = []
            continue

        quantidade = prever_quantidade(item, publico_esperado)
        comparacoes[item] = comparar_orcamentos(
            orcamentos, quantidade, dias_ate_evento, retirar)
    return comparacoes


def montar_plano_compras(orcamentos_por_item: Dict[str, List[Orcamento]], publico_esperado: int,
                         dias_ate_evento: int, retirar: bool = True) -> List[ResultadoComparacao]:
    '''Monta o plano de compras de um evento: a melhor opção de cada item.
    Itens sem orçamento ficam de fora. O total do plano é a soma dos custos.'''
    comparacoes = comparar_todos_itens(
        orcamentos_por_item, publico_esperado, dias_ate_evento, retirar)
    return [resultados[0] for resultados in comparacoes.values() if resultados]


def percentual_acima_do_melhor(comparacoes: Dict[str, List[ResultadoComparacao]]) -> Dict[str, Dict[str, float]]:
    '''Para o mapa de calor: quanto cada fornecedor cobra a mais que a melhor opção de cada item.
    Resultado: {item: {fornecedor: percentual}}, em que 0.0 é o melhor preço e 0.25 é 25% mais caro.
    Fornecedores que não entregam a tempo ficam de fora; itens sem opção válida também.'''
    mapa = {}
    for item, resultados in comparacoes.items():
        if not resultados or resultados[0].farol != FAROL_VERDE:
            continue
        melhor = resultados[0].custo_total
        mapa[item] = {r.orcamento.fornecedor: round((r.custo_total - melhor) / melhor, 4)
                      for r in resultados if r.atende_prazo}
    return mapa
