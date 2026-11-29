'''Extensão II: Dashboard de Compras (melhor opção x 2ª opção e dispersão de preços).'''
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

from src.domain.compras import FAROL_LARANJA, FAROL_VERDE, percentual_acima_do_melhor

VERDE_TITULO = "#1B5E20"
VERDE_MELHOR = "#2E7D32"
CINZA_SEGUNDA = "#9E9E9E"

# Degradê dos pontos: verde escuro (melhor preço) -> verde claro -> cinza (mais caro)
DEGRADE_PRECO = LinearSegmentedColormap.from_list(
    "preco_ong", ["#0D3B12", "#2E7D32", "#66BB6A", "#B9E0BB", "#BDBDBD"])
LIMITE_PERCENTUAL = 0.30  # de 30% a mais para cima, a cor é a mesma (cinza)
LIMITE_EIXO = 0.45        # pontos acima disso ficam na borda, com o valor escrito

# Nomes curtos dos fornecedores para os rótulos dos pontos
APELIDOS = {
    "Curiango Lanches": "Curiango", "Padaria Timirim": "Timirim", "Estação do Pão": "Estação",
    "Supermercado América": "América", "Coelho Diniz": "Coelho Diniz",
    "Stillo Distribuidora": "Stillo", "Artes Papelaria": "Artes", "Papelaria Carbono": "Carbono",
    "Loja Globo Esporte": "Globo",
}


def nome_curto(item):
    'Pastel (unidade) -> Pastel; deixa os rótulos dos gráficos mais limpos.'
    return item.split(" (")[0]


def formatar_reais(valor):
    '''R$ no padrão brasileiro. O "$" vai com barra (\\$) porque, no matplotlib,
    um texto entre dois "$" vira fórmula matemática.'''
    texto = f"{valor:,.2f}"
    return "R\\$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


def mostrar_dashboard_compras(comparacoes, publico, data_evento):
    'Abre a janela com os dois gráficos de compras.'
    melhores = [r[0]
                for r in comparacoes.values() if r and r[0].farol == FAROL_VERDE]
    if not melhores:
        raise ValueError(
            "Não há orçamentos cadastrados para montar o dashboard.")

    total = sum(r.custo_total for r in melhores)
    economia = sum(r[1].diferenca_melhor for r in comparacoes.values()
                   if len(r) > 1 and r[0].farol == FAROL_VERDE and r[1].farol == FAROL_LARANJA)

    figura = plt.figure(
        num="Dashboard de Compras - ONG IBIS - Esporte é Vida", figsize=(16, 9))
    figura.suptitle(f"Plano de compras: {publico} pessoas em {data_evento}   ·   "
                    f"Total {formatar_reais(total)}   ·   Economia {formatar_reais(economia)}",
                    fontsize=16, weight="bold", color=VERDE_TITULO)
    grade = figura.add_gridspec(1, 2, width_ratios=[1, 1.35], wspace=0.35)

    _grafico_melhor_x_segunda(figura.add_subplot(grade[0]), comparacoes)
    _grafico_dispersao(figura, figura.add_subplot(grade[1]), comparacoes)

    figura.subplots_adjust(left=0.12, right=0.93, top=0.86, bottom=0.18)
    plt.show()


def _grafico_melhor_x_segunda(eixo, comparacoes):
    'Gráfico A: barras lado a lado, melhor opção (verde) x 2ª opção (cinza), da maior economia para a menor.'
    pares = [(item, r[0], r[1]) for item, r in comparacoes.items()
             if len(r) > 1 and r[0].farol == FAROL_VERDE and r[1].farol == FAROL_LARANJA]
    # o gráfico desenha de baixo para cima
    pares.sort(key=lambda par: par[2].diferenca_melhor)

    posicoes = np.arange(len(pares))
    altura = 0.38
    barras_melhor = eixo.barh(posicoes + altura / 2, [p[1].custo_total for p in pares], height=altura,
                              color=VERDE_MELHOR, label="Melhor opção", edgecolor="white")
    barras_segunda = eixo.barh(posicoes - altura / 2, [p[2].custo_total for p in pares], height=altura,
                               color=CINZA_SEGUNDA, label="2ª opção", edgecolor="white")

    eixo.set_yticks(posicoes)
    eixo.set_yticklabels([f"{nome_curto(p[0])}\n(economia {formatar_reais(p[2].diferenca_melhor)})"
                          for p in pares], fontsize=9)
    eixo.bar_label(barras_melhor, labels=[p[1].orcamento.fornecedor for p in pares],
                   padding=4, fontsize=8, color="#1B1B1B")
    eixo.bar_label(barras_segunda, labels=[p[2].orcamento.fornecedor for p in pares],
                   padding=4, fontsize=8, color="#616161")

    eixo.set_title("A. Melhor opção x 2ª opção, por item (custo total)")
    eixo.set_xlabel("Custo total (R$)")
    eixo.grid(axis="x", alpha=0.3)
    eixo.set_axisbelow(True)
    for lado in ("top", "right"):
        eixo.spines[lado].set_visible(False)
    # espaço para o nome do fornecedor
    eixo.set_xlim(0, max(p[2].custo_total for p in pares) * 1.35)
    eixo.legend(loc="lower right")


def _grafico_dispersao(figura, eixo, comparacoes):
    '''Gráfico B: um ponto por fornecedor em cada item. A posição e a cor mostram
    quanto ele cobra a mais que o melhor preço (verde escuro = melhor, cinza = mais caro).'''
    mapa = percentual_acima_do_melhor(comparacoes)
    # itens com mais de um fornecedor
    itens = [item for item in mapa if len(mapa[item]) > 1]
    itens.reverse()  # o gráfico desenha de baixo para cima; assim o primeiro item fica no topo

    for linha, item in enumerate(itens):
        valores = sorted(mapa[item].items(), key=lambda par: par[1])
        posicoes = [min(v, LIMITE_EIXO) for _, v in valores]
        eixo.plot([0, max(posicoes)], [linha, linha],
                  color="#D0D0D0", linewidth=2, zorder=1)
        pontos = eixo.scatter(posicoes, [linha] * len(posicoes), c=[v for _, v in valores],
                              cmap=DEGRADE_PRECO, vmin=0, vmax=LIMITE_PERCENTUAL, s=160,
                              edgecolors="white", linewidths=1.5, zorder=2)
        # Rótulos acima dos pontos. Se um ponto está muito perto do anterior, o rótulo dele
        # vai para baixo do ponto, para os textos não se sobreporem.
        x_anterior = None
        acima_anterior = False
        for (fornecedor, valor), x in zip(valores, posicoes):
            texto = "melhor" if valor == 0 else f"+{valor * 100:.0f}%"
            perto = x_anterior is not None and x - x_anterior < 0.11
            acima = not acima_anterior if perto else True
            eixo.annotate(f"{APELIDOS.get(fornecedor, fornecedor)} {texto}", (x, linha),
                          textcoords="offset points", xytext=(0, 9 if acima else -9), ha="center",
                          va="bottom" if acima else "top", fontsize=7.5, color="#1B1B1B")
            x_anterior, acima_anterior = x, acima

    eixo.set_yticks(range(len(itens)))
    eixo.set_yticklabels([nome_curto(i) for i in itens], fontsize=9)
    eixo.set_ylim(-0.6, len(itens) - 0.2)
    eixo.set_xlim(-0.03, LIMITE_EIXO + 0.05)
    eixo.set_xticks([0, 0.1, 0.2, 0.3, 0.4])
    eixo.set_xticklabels(["melhor", "+10%", "+20%", "+30%", "+40% ou +"])
    eixo.set_xlabel("Quanto o fornecedor cobra a mais que o melhor preço")
    eixo.set_title(
        "B. Dispersão de preços: onde cada fornecedor fica em relação ao melhor")
    eixo.grid(axis="x", alpha=0.3)
    eixo.set_axisbelow(True)
    for lado in ("top", "right", "left"):
        eixo.spines[lado].set_visible(False)
    eixo.tick_params(axis="y", length=0)

    barra = figura.colorbar(pontos, ax=eixo, fraction=0.03, pad=0.02)
    barra.set_ticks([0, 0.1, 0.2, 0.3])
    barra.set_ticklabels(["melhor", "+10%", "+20%", "+30%+"])
    barra.outline.set_visible(False)
