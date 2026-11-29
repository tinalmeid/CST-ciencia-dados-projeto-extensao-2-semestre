import tkinter as tk
from datetime import date, datetime
from tkinter import messagebox, ttk

from src.domain.compras import (comparar_orcamentos, montar_plano_compras,
                                prever_quantidade)
from src.domain.entities import ITENS_ORCAMENTO
from src.ui.orcamentos_window import converter_inteiro, formatar_reais

COR_VERDE = "#2E7D32"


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


def descrever_situacao(resultado, posicao):
    'Texto da coluna Situação: melhor opção, prazo e avisos do fornecedor.'
    if not resultado.atende_prazo:
        situacao = "Não atende o prazo"
    elif posicao == 0:
        situacao = "Melhor opção"
    else:
        situacao = "Atende"

    if resultado.observacoes:
        situacao += " | " + "; ".join(resultado.observacoes)
    return situacao


class JanelaComparador:
    'Extensão II: previsão de quantidade, comparação de orçamentos e plano de compras.'

    def __init__(self, root, repositorio_orcamentos):
        self.repo = repositorio_orcamentos
        self.janela = tk.Toplevel(root)
        self.janela.title("Comparador de Compras - ONG IBIS - Esporte é Vida")
        self.janela.geometry("1020x640")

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
        'Tabela de resultados e texto da recomendação.'
        colunas = ("item", "fornecedor", "quantidade", "preco",
                   "frete", "total", "prazo", "situacao")
        self.tabela = ttk.Treeview(
            self.janela, columns=colunas, show="headings", height=13)

        titulos = {"item": "Item", "fornecedor": "Fornecedor", "quantidade": "Qtd", "preco": "Preço",
                   "frete": "Frete", "total": "Custo total", "prazo": "Prazo", "situacao": "Situação"}
        larguras = {"item": 250, "fornecedor": 175, "quantidade": 45, "preco": 75,
                    "frete": 75, "total": 90, "prazo": 65, "situacao": 205}
        for coluna in colunas:
            self.tabela.heading(coluna, text=titulos[coluna])
            self.tabela.column(coluna, width=larguras[coluna])
        self.tabela.tag_configure("melhor", background="#C8E6C9")
        self.tabela.tag_configure("fora_prazo", foreground="#C62828")
        self.tabela.pack(padx=10, pady=5)

        self.label_recomendacao = tk.Label(self.janela, text="", fg=COR_VERDE, wraplength=920,
                                           justify="left", font=("Calibri", 11, "bold"))
        self.label_recomendacao.pack(pady=10)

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

        self._mostrar(resultados, marcar_melhor=True)
        self.label_recomendacao.config(
            text=self._texto_recomendacao(resultados, dias))

    def plano_click(self):
        'Monta o plano de compras com o melhor fornecedor de cada item.'
        try:
            dias = calcular_dias_ate(self.entry_data.get())
            publico = converter_inteiro(
                self.entry_publico.get(), "Público esperado")
            orcamentos_por_item = {item: self.repo.buscar_por_item(
                item) for item in ITENS_ORCAMENTO}
            plano = montar_plano_compras(
                orcamentos_por_item, publico, dias, self.var_retirar.get())
            if not plano:
                raise ValueError(
                    "Não há orçamentos cadastrados para montar o plano.")
        except ValueError as e:
            messagebox.showerror("Erro", str(e), parent=self.janela)
            return

        self._mostrar(plano, marcar_melhor=False)
        total = sum(r.custo_total for r in plano)
        fora_prazo = [r.orcamento.item for r in plano if not r.atende_prazo]
        texto = (f"Plano de compras para {publico} pessoas ({dias} dias até o evento): "
                 f"{len(plano)} item(ns), custo total de {formatar_reais(total)}.")
        if fora_prazo:
            texto += f" Atenção: sem fornecedor a tempo para {', '.join(fora_prazo)}."
        self.label_recomendacao.config(text=texto)

    # ---------------------------------------------------------
    # Apoio
    # ---------------------------------------------------------
    def _item_escolhido(self):
        item = self.combo_item.get()
        if not item:
            raise ValueError("Escolha um item.")
        return item

    def _mostrar(self, resultados, marcar_melhor):
        'Preenche a tabela com os resultados.'
        for linha in self.tabela.get_children():
            self.tabela.delete(linha)

        for posicao, r in enumerate(resultados):
            if not r.atende_prazo:
                tags = ("fora_prazo",)
            elif marcar_melhor and posicao == 0:
                tags = ("melhor",)
            else:
                tags = ()

            situacao = descrever_situacao(r, posicao) if marcar_melhor else (
                "Atende" if r.atende_prazo else "Não atende o prazo")
            self.tabela.insert("", tk.END, tags=tags, values=(
                r.orcamento.item,
                r.orcamento.fornecedor,
                r.quantidade_compra,
                formatar_reais(r.orcamento.preco_unitario),
                formatar_reais(r.frete_aplicado),
                formatar_reais(r.custo_total),
                f"{r.orcamento.prazo_entrega_dias} dia(s)",
                situacao
            ))

    def _texto_recomendacao(self, resultados, dias):
        'Frase de recomendação para o item comparado.'
        melhor = resultados[0]
        if not melhor.atende_prazo:
            return f"Nenhum fornecedor entrega a tempo ({dias} dias até o evento)."

        texto = (f"Recomendação: comprar {melhor.quantidade_compra} x {melhor.orcamento.item} "
                 f"de {melhor.orcamento.fornecedor}, custo total de {formatar_reais(melhor.custo_total)}.")
        if len(resultados) > 1 and resultados[1].atende_prazo:
            economia = resultados[1].custo_total - melhor.custo_total
            texto += (f" Economia de {formatar_reais(economia)} em relação à segunda opção "
                      f"({resultados[1].orcamento.fornecedor}).")
        return texto
