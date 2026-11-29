
'''Extensão II: janela de cadastro e consulta dos orçamentos de fornecedores.'''
import tkinter as tk
from tkinter import messagebox, ttk

from src.domain.entities import ITENS_ORCAMENTO, Orcamento


def converter_numero(texto, nome_campo):
    'Converte o texto digitado em número; aceita vírgula ou ponto (7,50 ou 7.50).'
    try:
        return float(texto.strip().replace(",", "."))
    except ValueError as exc:
        raise ValueError(
            f"O campo '{nome_campo}' deve ser um número.") from exc


def converter_inteiro(texto, nome_campo):
    'Converte o texto digitado em número inteiro.'
    try:
        return int(texto.strip())
    except ValueError as exc:
        raise ValueError(
            f"O campo '{nome_campo}' deve ser um número inteiro.") from exc


def formatar_reais(valor):
    'Formata no padrão brasileiro: 1719.5 -> R$ 1.719,50.'
    texto = f"{valor:,.2f}"  # padrão americano: 1,719.50
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


class JanelaOrcamentos:
    'Extensão II: janela de cadastro e consulta dos orçamentos de fornecedores.'

    def __init__(self, root, repositorio_orcamentos):
        self.repo = repositorio_orcamentos
        self.janela = tk.Toplevel(root)
        self.janela.title("Orçamentos - ONG IBIS - Esporte é Vida")
        self.janela.geometry("900x600")

        self._montar_formulario()
        self._montar_lista()
        self.atualizar_lista()

    def _montar_formulario(self):
        'Formulário de cadastro de um orçamento.'
        tk.Label(self.janela, text="Cadastro de Orçamentos",
                 font=("Calibri", 16, "bold"), fg="#1B5E20").pack(pady=(15, 5))

        frame = tk.Frame(self.janela)
        frame.pack(pady=5)

        # Linha 1: fornecedor e item
        tk.Label(frame, text="Fornecedor: ", font=("Calibri", 10, "bold"), fg="#1B5E20").grid(
            row=0, column=0, sticky="e", pady=4)
        self.combo_fornecedor = ttk.Combobox(frame, width=28)
        self.combo_fornecedor.grid(row=0, column=1, pady=4)

        tk.Label(frame, text="Item: ", font=("Calibri", 10, "bold"), fg="#1B5E20").grid(
            row=0, column=2, sticky="e", pady=4)
        self.combo_item = ttk.Combobox(
            frame, values=ITENS_ORCAMENTO, state="readonly", width=34)
        self.combo_item.grid(row=0, column=3, pady=4)

        # Linha 2: preço e frete
        tk.Label(frame, text="Preço unitário (R$): ", font=(
            "Calibri", 10, "bold"), fg="#1B5E20").grid(row=1, column=0, sticky="e", pady=4)
        self.entry_preco = tk.Entry(frame, width=31)
        self.entry_preco.grid(row=1, column=1, pady=4)

        tk.Label(frame, text="Frete p/ entrega (R$): ", font=("Calibri",
                 10, "bold"), fg="#1B5E20").grid(row=1, column=2, sticky="e", pady=4)
        self.entry_frete = tk.Entry(frame, width=37)
        self.entry_frete.grid(row=1, column=3, pady=4)

        # Linha 3: prazo e quantidade mínima
        tk.Label(frame, text="Prazo de entrega (dias): ", font=(
            "Calibri", 10, "bold"), fg="#1B5E20").grid(row=2, column=0, sticky="e", pady=4)
        self.entry_prazo = tk.Entry(frame, width=31)
        self.entry_prazo.grid(row=2, column=1, pady=4)

        tk.Label(frame, text="Quantidade mínima: ", font=(
            "Calibri", 10, "bold"), fg="#1B5E20").grid(row=2, column=2, sticky="e", pady=4)
        self.entry_minimo = tk.Entry(frame, width=37)
        self.entry_minimo.grid(row=2, column=3, pady=4)

        # Linha 4: retirada
        tk.Label(frame, text="Aceita retirada? ", font=("Calibri", 10, "bold"), fg="#1B5E20").grid(
            row=3, column=0, sticky="e", pady=4)
        self.combo_retirada = ttk.Combobox(
            frame, values=["Sim", "Não"], state="readonly", width=28)
        self.combo_retirada.grid(row=3, column=1, pady=4)

        self._valores_padrao()

        tk.Button(self.janela, text="Salvar Orçamento", command=self.salvar_click, bg="#2E7D32", fg="white",
                  font=("Calibri", 10, "bold"), width=25).pack(pady=10)

    def _valores_padrao(self):
        'Valores mais comuns nos orçamentos da ONG, para agilizar o cadastro.'
        self.entry_frete.insert(0, "0")
        self.entry_minimo.insert(0, "0")
        self.combo_retirada.set("Sim")

    def _montar_lista(self):
        'Tabela com os orçamentos cadastrados.'
        tk.Label(self.janela, text="Orçamentos cadastrados",
                 font=("Calibri", 11, "bold")).pack()

        colunas = ("fornecedor", "item", "preco",
                   "frete", "prazo", "minimo", "retirada")

        # Botão preso embaixo; a tabela (com barra de rolagem) ocupa o espaço que sobra
        tk.Button(self.janela, text="Excluir selecionado", command=self.excluir_click, bg="#E57373", fg="white",
                  width=25).pack(side="bottom", pady=10)
        quadro_tabela = tk.Frame(self.janela)
        quadro_tabela.pack(padx=10, pady=5, fill="both", expand=True)
        self.tabela = ttk.Treeview(
            quadro_tabela, columns=colunas, show="headings", height=10)
        rolagem = ttk.Scrollbar(
            quadro_tabela, orient="vertical", command=self.tabela.yview)
        self.tabela.configure(yscrollcommand=rolagem.set)
        rolagem.pack(side="right", fill="y")

        titulos = {"fornecedor": "Fornecedor", "item": "Item", "preco": "Preço", "frete": "Frete",
                   "prazo": "Prazo", "minimo": "Mínimo", "retirada": "Retirada"}
        larguras = {"fornecedor": 170, "item": 230, "preco": 70, "frete": 70,
                    "prazo": 60, "minimo": 60, "retirada": 70}
        for coluna in colunas:
            self.tabela.heading(coluna, text=titulos[coluna])
            self.tabela.column(coluna, width=larguras[coluna])
        self.tabela.pack(side="left", fill="both", expand=True)

    def atualizar_lista(self):
        'Recarrega a tabela e a lista de fornecedores a partir do banco.'
        for linha in self.tabela.get_children():
            self.tabela.delete(linha)

        df = self.repo.buscar_todos()
        for _, orc in df.iterrows():
            self.tabela.insert("", tk.END, iid=str(orc['id']), values=(
                orc['fornecedor'],
                orc['item'],
                formatar_reais(orc['preco_unitario']),
                formatar_reais(orc['frete']),
                f"{orc['prazo_entrega_dias']} dia(s)",
                orc['quantidade_minima'],
                "Sim" if orc['aceita_retirada'] else "Não"
            ))

        # Fornecedores já cadastrados aparecem como sugestão (evita nomes digitados diferentes)
        if not df.empty:
            self.combo_fornecedor['values'] = sorted(
                df['fornecedor'].unique().tolist())

    def salvar_click(self):
        'Evento do botão Salvar Orçamento.'
        try:
            orcamento = Orcamento(
                fornecedor=self.combo_fornecedor.get().strip(),
                item=self.combo_item.get(),
                preco_unitario=converter_numero(
                    self.entry_preco.get(), "Preço unitário"),
                frete=converter_numero(self.entry_frete.get(), "Frete"),
                prazo_entrega_dias=converter_inteiro(
                    self.entry_prazo.get(), "Prazo de entrega"),
                quantidade_minima=converter_inteiro(
                    self.entry_minimo.get(), "Quantidade mínima"),
                aceita_retirada=(self.combo_retirada.get() == "Sim")
            )
            self.repo.salvar(orcamento)
            self.atualizar_lista()
            self._limpar_campos()
        except ValueError as e:
            messagebox.showerror(
                "Erro", f"Não foi possível salvar o orçamento: {e}", parent=self.janela)

    def _limpar_campos(self):
        'Limpa preço, prazo e item; mantém o fornecedor para cadastrar o próximo item dele.'
        self.combo_item.set('')
        self.entry_preco.delete(0, tk.END)

    def excluir_click(self):
        'Exclui o orçamento selecionado na tabela, depois de confirmar.'
        selecionado = self.tabela.selection()
        if not selecionado:
            messagebox.showwarning(
                "Atenção", "Selecione um orçamento na tabela.", parent=self.janela)
            return

        valores = self.tabela.item(selecionado[0], "values")
        if messagebox.askyesno("Confirmar", f"Excluir o orçamento de {valores[1]} ({valores[0]})?",
                               parent=self.janela):
            self.repo.excluir(int(selecionado[0]))
            self.atualizar_lista()
