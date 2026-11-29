'''Extensão II: janela do comparador de compras e do plano de compras do evento.'''
import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk

from src.domain.compras import (CONSUMO_REFERENCIA, FAROL_LARANJA, FAROL_VERDE,
                                comparar_orcamentos, comparar_todos_itens, prever_quantidade)
from src.domain.entities import ITENS_ORCAMENTO
from src.ui.orcamentos_window import converter_inteiro, formatar_reais

COR_VERDE = "#2E7D32"
COR_LARANJA = "#E65100"
COR_CINZA = "#616161"

# Farol: cor de fundo de cada situação na tabela
CORES_FAROL = {
    "verde": "#C8E6C9",     # melhor opção
    "laranja": "#FFE0B2",   # atende, mas é mais caro
    "vermelho": "#FFCDD2",  # não atende o prazo
    "cinza": "#CFCFCF",     # não se aplica
}


def calcular_dias_ate(texto_data):
    'Converte "13/12/2026" em quantos dias faltam a partir de hoje.'
    try:
        data_evento = datetime.strptime(texto_data.strip(), "%d/%m/%Y").date()
    except ValueError:
        raise ValueError("A data do evento deve estar no formato dd/mm/aaaa.")

    dias = (data_evento - date.today()).days
    if dias < 0:
        raise ValueError("A data do evento já passou.")
    return dias


def descrever_situacao(resultado):
    'Texto da coluna Situação, de acordo com o farol.'
    if resultado.farol == FAROL_VERDE:
        situacao = "Melhor opção"
    elif resultado.farol == FAROL_LARANJA:
        situacao = f"Atende, mais caro (+{formatar_reais(resultado.diferenca_melhor)})"
    else:
        situacao = "Não atende o prazo"

    if resultado.observacoes:
        situacao += " | " + "; ".join(resultado.observacoes)
    return situacao


class JanelaComparador:
    'Extensão II: previsão de quantidade, comparação de orçamentos e plano de compras.'

    def __init__(self, root, repositorio_orcamentos):
        self.repo = repositorio_orcamentos
        self.janela = tk.Toplevel(root)
        self.janela.title("Comparador de Compras - ONG IBIS - Esporte é Vida")
        self.janela.geometry("1060x700")

        self._montar_parametros()
        self._montar_resultado()

    def _montar_parametros(self):
        'Dados do próximo evento e escolha do item.'
        tk.Label(self.janela, text="Comparador de Compras", fg=COR_VERDE,
                 font=("Calibri", 16, "bold")).pack(pady=(15, 5))

        frame = tk.Frame(self.janela)
        frame.pack(pady=5)

        # Linha 1: dados do evento
        tk.Label(frame, text="Data do evento: ", font=("Calibri", 10, "bold")).grid(
            row=0, column=0, sticky="e", pady=4)
        self.entry_data = tk.Entry(frame, width=14)
        self.entry_data.grid(row=0, column=1, sticky="w", pady=4)
        self.entry_data.insert(0, "13/12/2026")

        tk.Label(frame, text="Público esperado: ", font=("Calibri", 10, "bold")).grid(
            row=0, column=2, sticky="e", pady=4)
        self.entry_publico = tk.Entry(frame, width=10)
        self.entry_publico.grid(row=0, column=3, sticky="w", pady=4)
        self.entry_publico.insert(0, "55")

        self.var_retirar = tk.BooleanVar(value=True)
        tk.Checkbutton(frame, text="Voluntários vão retirar (sem frete)",
                       variable=self.var_retirar).grid(row=0, column=4, columnspan=2, padx=10, pady=4)

        # Linha 2: um item
        tk.Label(frame, text="Item: ", font=("Calibri", 10, "bold")).grid(
            row=1, column=0, sticky="e", pady=4)
        self.combo_item = ttk.Combobox(
            frame, values=ITENS_ORCAMENTO, state="readonly", width=36)
        self.combo_item.grid(row=1, column=1, columnspan=2, sticky="w", pady=4)

        tk.Label(frame, text="Quantidade: ", font=("Calibri", 10, "bold")).grid(
            row=1, column=3, sticky="e", pady=4)
        self.entry_quantidade = tk.Entry(frame, width=10)
        self.entry_quantidade.grid(row=1, column=4, sticky="w", pady=4)

        botoes = tk.Frame(self.janela)
        botoes.pack(pady=8)
        tk.Button(botoes, text="Prever quantidade", command=self.prever_click, bg=COR_VERDE, fg="white",
                  font=("Calibri", 10, "bold"), width=20).grid(row=0, column=0, padx=5)
        tk.Button(botoes, text="Comparar item", command=self.comparar_click, bg=COR_VERDE, fg="white",
                  font=("Calibri", 10, "bold"), width=20).grid(row=0, column=1, padx=5)
        tk.Button(botoes, text="PLANO DE COMPRAS DO EVENTO", command=self.plano_click, bg="#1B5E20", fg="white",
                  font=("Calibri", 10, "bold"), width=30).grid(row=0, column=2, padx=5)

    def _montar_resultado(self):
        'Tabela de resultados, legenda do farol e as frases de recomendação.'
        colunas = ("item", "fornecedor", "quantidade", "preco",
                   "frete", "total", "prazo", "situacao")
        self.tabela = ttk.Treeview(
            self.janela, columns=colunas, show="headings", height=14)

        titulos = {"item": "Item", "fornecedor": "Fornecedor", "quantidade": "Qtd", "preco": "Preço",
                   "frete": "Frete", "total": "Custo total", "prazo": "Prazo", "situacao": "Situação"}
        larguras = {"item": 240, "fornecedor": 165, "quantidade": 45, "preco": 75,
                    "frete": 70, "total": 90, "prazo": 65, "situacao": 270}
        for coluna in colunas:
            self.tabela.heading(coluna, text=titulos[coluna])
            self.tabela.column(coluna, width=larguras[coluna])
        for farol, cor in CORES_FAROL.items():
            self.tabela.tag_configure(farol, background=cor)
        self.tabela.pack(padx=10, pady=5)

        # Legenda do farol
        legenda = tk.Frame(self.janela)
        legenda.pack()
        textos = [("verde", "Melhor opção"), ("laranja", "Atende, mais caro"),
                  ("vermelho", "Não atende o prazo"), ("cinza", "Não se aplica")]
        for coluna, (farol, texto) in enumerate(textos):
            tk.Label(legenda, text=f"  {texto}  ", bg=CORES_FAROL[farol]).grid(
                row=0, column=coluna, padx=4)

        # Frases: recomendação (verde) e comparação/atenção (laranja)
        self.label_recomendacao = tk.Label(self.janela, text="", fg=COR_VERDE, wraplength=1000,
                                           justify="left", font=("Calibri", 11, "bold"))
        self.label_recomendacao.pack(pady=(10, 0))
        self.label_atencao = tk.Label(self.janela, text="", fg=COR_LARANJA, wraplength=1000,
                                      justify="left", font=("Calibri", 10, "bold"))
        self.label_atencao.pack(pady=(4, 0))
        self.label_nao_se_aplica = tk.Label(self.janela, text="", fg=COR_CINZA, wraplength=1000,
                                            justify="left", font=("Calibri", 10))
        self.label_nao_se_aplica.pack(pady=(4, 10))

    # ---------------------------------------------------------
    # Ações dos botões
    # ---------------------------------------------------------
    def prever_click(self):
        'Preenche a quantidade com a previsão para o público esperado.'
        try:
            item = self._item_escolhido()
            publico = converter_inteiro(
                self.entry_publico.get(), "Público esperado")
            quantidade = prever_quantidade(item, publico)
            self.entry_quantidade.delete(0, tk.END)
            self.entry_quantidade.insert(0, str(quantidade))
        except ValueError as e:
            messagebox.showerror("Erro", str(e), parent=self.janela)

    def comparar_click(self):
        'Compara os orçamentos do item escolhido.'
        try:
            item = self._item_escolhido()
            dias = calcular_dias_ate(self.entry_data.get())
            if not self.entry_quantidade.get().strip():
                # Sem quantidade digitada, usa a previsão para o público esperado
                publico = converter_inteiro(
                    self.entry_publico.get(), "Público esperado")
                self.entry_quantidade.insert(
                    0, str(prever_quantidade(item, publico)))
            quantidade = converter_inteiro(
                self.entry_quantidade.get(), "Quantidade")

            orcamentos = self.repo.buscar_por_item(item)
            if not orcamentos:
                raise ValueError(
                    f"Não há orçamentos cadastrados para: {item}.")

            resultados = comparar_orcamentos(
                orcamentos, quantidade, dias, self.var_retirar.get())
        except ValueError as e:
            messagebox.showerror("Erro", str(e), parent=self.janela)
            return

        self._limpar_tabela()
        for resultado in resultados:
            self._inserir_resultado(resultado)
        self.label_nao_se_aplica.config(text="")
        self._frases_do_item(resultados, dias)

    def plano_click(self):
        'Mostra todas as opções de cada item, com a melhor em verde, e o custo total do evento.'
        try:
            dias = calcular_dias_ate(self.entry_data.get())
            publico = converter_inteiro(
                self.entry_publico.get(), "Público esperado")
            orcamentos_por_item = {item: self.repo.buscar_por_item(
                item) for item in ITENS_ORCAMENTO}
            comparacoes = comparar_todos_itens(
                orcamentos_por_item, publico, dias, self.var_retirar.get())
        except ValueError as e:
            messagebox.showerror("Erro", str(e), parent=self.janela)
            return

        self._limpar_tabela()
        total = 0.0
        economia = 0.0
        sem_orcamento = []
        sem_fornecedor_a_tempo = []
        # (item, motivo): vão para o fim da tabela, separados dos orçados
        nao_se_aplica = []

        for item in ITENS_ORCAMENTO:
            if item not in CONSUMO_REFERENCIA:
                nao_se_aplica.append(
                    (item, "Não se aplica: fora do consumo padrão do evento"))
                continue

            resultados = comparacoes[item]
            if not resultados:
                nao_se_aplica.append(
                    (item, "Não se aplica: sem orçamento cadastrado"))
                sem_orcamento.append(item)
                continue

            for resultado in resultados:
                self._inserir_resultado(resultado)

            melhor = resultados[0]
            if melhor.farol == FAROL_VERDE:
                total += melhor.custo_total
                if len(resultados) > 1 and resultados[1].farol == FAROL_LARANJA:
                    economia += resultados[1].diferenca_melhor
            else:
                sem_fornecedor_a_tempo.append(item)

        # Itens que não entram no plano ficam no fim, depois de todos os orçados
        for item, motivo in nao_se_aplica:
            self._inserir_nao_se_aplica(item, motivo)

        itens_no_plano = len(CONSUMO_REFERENCIA) - \
            len(sem_orcamento) - len(sem_fornecedor_a_tempo)
        self.label_recomendacao.config(
            text=(f"Plano de compras para {publico} pessoas ({dias} dias até o evento): "
                  f"{itens_no_plano} item(ns) na melhor opção, custo total de {formatar_reais(total)}."))

        avisos = []
        if economia > 0:
            avisos.append(f"Escolhendo a melhor opção de cada item, a economia é de {formatar_reais(economia)} "
                          f"em relação à segunda opção.")
        if sem_fornecedor_a_tempo:
            avisos.append(
                f"Sem fornecedor a tempo para: {', '.join(sem_fornecedor_a_tempo)}.")
        self.label_atencao.config(text=" ".join(avisos))

        # Em cinza, numa linha própria: o que ainda não foi orçado
        if sem_orcamento:
            self.label_nao_se_aplica.config(
                text=f"Falta orçamento para: {', '.join(sem_orcamento)}.")
        else:
            self.label_nao_se_aplica.config(text="")

    # ---------------------------------------------------------
    # Apoio
    # ---------------------------------------------------------
    def _item_escolhido(self):
        item = self.combo_item.get()
        if not item:
            raise ValueError("Escolha um item.")
        return item

    def _limpar_tabela(self):
        for linha in self.tabela.get_children():
            self.tabela.delete(linha)

    def _inserir_resultado(self, resultado):
        'Insere uma opção de fornecedor, com a cor do farol.'
        self.tabela.insert("", tk.END, tags=(resultado.farol,), values=(
            resultado.orcamento.item,
            resultado.orcamento.fornecedor,
            resultado.quantidade_compra,
            formatar_reais(resultado.orcamento.preco_unitario),
            formatar_reais(resultado.frete_aplicado),
            formatar_reais(resultado.custo_total),
            f"{resultado.orcamento.prazo_entrega_dias} dia(s)",
            descrever_situacao(resultado)
        ))

    def _inserir_nao_se_aplica(self, item, motivo):
        'Linha cinza: item que não entra no plano, com o motivo.'
        self.tabela.insert("", tk.END, tags=("cinza",),
                           values=(item, "-", "-", "-", "-", "-", "-", motivo))

    def _frases_do_item(self, resultados, dias):
        'Recomendação (verde) e comparação com a segunda opção (laranja).'
        melhor = resultados[0]
        if melhor.farol != FAROL_VERDE:
            self.label_recomendacao.config(text="")
            self.label_atencao.config(
                text=f"Nenhum fornecedor entrega a tempo ({dias} dias até o evento).")
            return

        self.label_recomendacao.config(
            text=(f"Recomendação: comprar {melhor.quantidade_compra} x {melhor.orcamento.item} "
                  f"de {melhor.orcamento.fornecedor}, custo total de {formatar_reais(melhor.custo_total)}."))

        if len(resultados) > 1 and resultados[1].farol == FAROL_LARANJA:
            self.label_atencao.config(
                text=(f"Economia de {formatar_reais(resultados[1].diferenca_melhor)} em relação à segunda opção "
                      f"({resultados[1].orcamento.fornecedor})."))
        else:
            self.label_atencao.config(text="")
