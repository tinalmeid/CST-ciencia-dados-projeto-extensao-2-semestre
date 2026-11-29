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
    return resultados


def montar_plano_compras(orcamentos_por_item: Dict[str, List[Orcamento]], publico_esperado: int,
                         dias_ate_evento: int, retirar: bool = True) -> List[ResultadoComparacao]:
    '''Monta o plano de compras de um evento: para cada item com consumo de referência
    e com orçamentos cadastrados, prevê a quantidade e escolhe a melhor opção.
    Itens sem orçamento ficam de fora. O total do plano é a soma dos custos.'''
    plano = []
    for item in CONSUMO_REFERENCIA:
        orcamentos = orcamentos_por_item.get(item, [])
        if not orcamentos:
            continue

        quantidade = prever_quantidade(item, publico_esperado)
        resultados = comparar_orcamentos(
            orcamentos, quantidade, dias_ate_evento, retirar)
        plano.append(resultados[0])
    return plano
