'''Interface gráfica do Sistema de Gestão da ONG IBIS - Esporte é Vida.'''
import random
import tkinter as tk
from tkinter import messagebox, ttk

import matplotlib.pyplot as plt

from src.domain.entities import Pesquisa
from src.ui.comparador_window import JanelaComparador
from src.ui.orcamentos_window import JanelaOrcamentos

# Extensão II: opção da caixa de eventos que mostra todos juntos
TODOS_EVENTOS = "Todos os eventos"

# Extensão II: cores do dashboard na identidade visual da ONG
# Tons de verde do mais escuro ao mais claro (degraus testados para serem distinguíveis)
TONS_VERDE = ["#0D3B12", "#2E7D32", "#66BB6A", "#B9E0BB"]
# Tons de cinza para o que é ruim (pedidos de melhoria e notas de detratores)
TONS_CINZA = ["#616161", "#9E9E9E", "#D0D0D0"]
CORES_ESCURAS = {"#0D3B12", "#2E7D32", "#616161"}  # recebem texto branco

ORDEM_FAIXA = ["Até 12 anos", "13 a 17 anos",
               "18 a 25 anos", "Acima de 25 anos"]
ORDEM_FREQUENCIA = ["Venho em todos", "Venho às vezes", "Primeira vez"]
RESPOSTA_POSITIVA = "Nada, está tudo ótimo"


class SistemaONGApp:
    'Janela principal: menu, pesquisa NPS, dashboard e acesso às compras.'

    def __init__(self, root, repository, modo_dev=False, repositorio_orcamentos=None):
        self.repo = repository
        self.repositorio_orcamentos = repositorio_orcamentos
        self.modo_dev = modo_dev
        self.root = root
        self.root.title("Sistema de Gestão - ONG IBIS - Esporte é Vida")
        self.root.geometry("420x500")

        # Campos do formulário da pesquisa: criados de verdade ao abrir a janela da pesquisa
        self.janela_pesquisa = None
        self.entry_evento = None
        self.combo_faixa = None
        self.combo_bairro = None
        self.combo_atividade = None
        self.entry_melhoria = None
        self.combo_frequencia = None
        self.entry_nps = None

        self._montar_menu()

    # =========================================================
    # Extensão II: tela inicial (menu)
    # =========================================================
    def _montar_menu(self):
        'Tela inicial: separada por assunto (Pesquisa NPS e Compras).'
        cor_acao = "#388E3C"          # botões que registram dados
        cor_visualizacao = "#757575"  # botões que só mostram informação
        cor_titulo = "#1B5E20"        # títulos e legendas
        fonte_botao = ("Calibri", 10, "bold")

        tk.Label(self.root, text="ONG IBIS - Esporte é Vida", fg=cor_titulo,
                 font=("Calibri", 16, "bold")).pack(pady=(20, 0))
        tk.Label(self.root, text="Sistema de Gestão",
                 fg=cor_titulo).pack(pady=(0, 15))

        # --- Pesquisa NPS: coletar e visualizar ---
        # Os elementos de cada seção ficam num quadro e ocupam a mesma largura (fill="x")
        secao_nps = tk.Frame(self.root)
        secao_nps.pack()
        tk.Label(secao_nps, text="Pesquisa NPS", fg=cor_titulo,
                 font=("Calibri", 11, "bold")).pack(pady=(0, 6))
        tk.Button(secao_nps, text="PESQUISA NPS", command=self.abrir_pesquisa, bg=cor_acao, fg="white",
                  font=fonte_botao, width=30).pack(fill="x", pady=4)

        tk.Label(secao_nps, text="Evento do dashboard", fg="grey",
                 font=("Calibri", 9)).pack(anchor="w", pady=(10, 0))
        self.combo_evento_dashboard = ttk.Combobox(
            secao_nps, state="readonly",
            postcommand=self._atualizar_eventos_dashboard)
        self.combo_evento_dashboard.pack(fill="x", pady=(2, 4))
        self.combo_evento_dashboard.set(TODOS_EVENTOS)

        tk.Button(secao_nps, text="DASHBOARD NPS", command=self.ver_dashboard_click, bg=cor_visualizacao,
                  fg="white", font=fonte_botao, width=30).pack(fill="x", pady=4)

        tk.Frame(self.root, height=2, bg="#A5D6A7", width=350).pack(pady=15)

        # --- Compras: registrar orçamentos e comparar ---
        secao_compras = tk.Frame(self.root)
        secao_compras.pack()
        tk.Label(secao_compras, text="Compras", fg=cor_titulo,
                 font=("Calibri", 11, "bold")).pack(pady=(0, 6))
        tk.Button(secao_compras, text="ORÇAMENTOS", command=self.abrir_orcamentos, bg=cor_acao, fg="white",
                  font=fonte_botao, width=30).pack(fill="x", pady=4)
        tk.Button(secao_compras, text="COMPARADOR DE COMPRAS", command=self.abrir_comparador,
                  bg=cor_visualizacao, fg="white", font=fonte_botao, width=30).pack(fill="x", pady=4)

        # --- Desenvolvimento (só com python main.py --dev) ---
        self.var_incluir_testes = tk.BooleanVar(value=False)
        if self.modo_dev:
            tk.Frame(self.root, height=2, bg="#ddd", width=350).pack(pady=10)
            tk.Button(self.root, text="[DEV] Gerar dados fake", command=self.gerar_dados_fake, bg="#9E9E9E",
                      fg="white", width=30).pack(pady=5)
            tk.Checkbutton(self.root, text="Incluir dados de teste no dashboard",
                           variable=self.var_incluir_testes).pack()

    def abrir_orcamentos(self):
        'Abre a janela de cadastro e consulta dos orçamentos de fornecedores.'
        JanelaOrcamentos(self.root, self.repositorio_orcamentos)

    def abrir_comparador(self):
        'Extensão II: abre a janela do comparador de compras.'
        JanelaComparador(self.root, self.repositorio_orcamentos)

    def _atualizar_eventos_dashboard(self):
        'Extensão II: busca os eventos no banco sempre que a caixa é aberta.'
        eventos = self.repo.listar_eventos(
            incluir_testes=self.var_incluir_testes.get())
        self.combo_evento_dashboard['values'] = [TODOS_EVENTOS] + eventos

    # =========================================================
    # Pesquisa NPS (formulário da Extensão I, agora em janela própria)
    # =========================================================
    def abrir_pesquisa(self):
        'Abre o formulário da pesquisa NPS em uma janela própria.'
        cor_titulo = "#1B5E20"
        cor_acao = "#2E7D32"
        fonte_rotulo = ("Calibri", 10, "bold")

        janela = tk.Toplevel(self.root)
        janela.title("Pesquisa NPS - ONG IBIS - Esporte é Vida")
        janela.geometry("600x480")
        self.janela_pesquisa = janela

        # Título
        tk.Label(janela, text="Pesquisa NPS - ONG IBIS - Esporte é Vida", fg=cor_titulo,
                 font=("Calibri", 16, "bold")).pack(pady=15)

        frame = tk.Frame(janela)
        frame.pack(pady=5, padx=10)

        # 1. Nome do Evento
        tk.Label(frame, text="Nome do Evento Atual: ", fg=cor_titulo,
                 font=fonte_rotulo).grid(row=0, column=0, sticky="e", pady=5)
        self.entry_evento = tk.Entry(frame, width=33)
        self.entry_evento.grid(row=0, column=1, pady=5)

        # 2. Faixa Etária
        tk.Label(frame, text="Faixa Etária: ", fg=cor_titulo,
                 font=fonte_rotulo).grid(row=1, column=0, sticky="e", pady=5)
        self.combo_faixa = ttk.Combobox(frame, values=[
            "Até 12 anos", "13 a 17 anos", "18 a 25 anos", "Acima de 25 anos"], state="readonly", width=30)
        self.combo_faixa.grid(row=1, column=1, pady=5)

        # 3. Mora no Bairro
        tk.Label(frame, text="Mora no Bairro? ", fg=cor_titulo,
                 font=fonte_rotulo).grid(row=2, column=0, sticky="e", pady=5)
        self.combo_bairro = ttk.Combobox(
            frame, values=["Sim", "Não"], state="readonly", width=30)
        self.combo_bairro.grid(row=2, column=1, pady=5)

        # 4. Atividade Favorita
        tk.Label(frame, text="Atividade Favorita: ", fg=cor_titulo,
                 font=fonte_rotulo).grid(row=3, column=0, sticky="e", pady=5)
        self.combo_atividade = ttk.Combobox(frame, values=[
            "Futebol / Futsal", "Dança", "Brincadeiras", "Pintura de Rosto"], state="readonly", width=30)
        self.combo_atividade.grid(row=3, column=1, pady=5)

        # 5. Melhoria Sugerida
        tk.Label(frame, text="Melhoria Sugerida: ", fg=cor_titulo,
                 font=fonte_rotulo).grid(row=4, column=0, sticky="e", pady=5)
        self.entry_melhoria = ttk.Combobox(frame, values=[
            "Organização / Horários", "Bebedouro / Lanches", "Materiais", "Nada, está tudo ótimo"],
            state="readonly", width=30)
        self.entry_melhoria.grid(row=4, column=1, pady=5)

        # 6. Frequência
        tk.Label(frame, text="Frequência de Participação: ", fg=cor_titulo,
                 font=fonte_rotulo).grid(row=5, column=0, sticky="e", pady=5)
        self.combo_frequencia = ttk.Combobox(frame, values=[
            "Primeira vez", "Venho às vezes", "Venho em todos"], state="readonly", width=30)
        self.combo_frequencia.grid(row=5, column=1, pady=5)

        # 7. Nota NPS
        tk.Label(frame, text="Nota NPS (0 a 10): ", fg=cor_titulo,
                 font=fonte_rotulo).grid(row=6, column=0, sticky="e", pady=5)
        self.entry_nps = tk.Entry(frame, width=33)
        self.entry_nps.grid(row=6, column=1, pady=5)

        # Botão
        tk.Button(janela, text="Salvar Pesquisa", command=self.salvar_click, bg=cor_acao, fg="white",
                  font=fonte_rotulo, width=25).pack(pady=15)

    def limpar_campos(self):
        'Limpa os campos do formulário (o nome do evento continua, para a próxima resposta).'
        self.combo_faixa.set('')
        self.combo_bairro.set('')
        self.combo_atividade.set('')
        self.entry_melhoria.set('')
        self.combo_frequencia.set('')
        self.entry_nps.delete(0, tk.END)

    def salvar_click(self):
        'Evento do botão Salvar Pesquisa.'
        try:
            # Trata o valor do campo NPS para garantir que seja um inteiro
            try:
                val_nps = int(self.entry_nps.get())
            except ValueError as exc:
                raise ValueError(
                    "A nota NPS deve ser um número inteiro.") from exc

            # Trata o valor do campo Mora no Bairro para booleano
            text_bairro = self.combo_bairro.get()
            if text_bairro == "Sim":
                bool_bairro = True
            elif text_bairro == "Não":
                bool_bairro = False
            else:
                raise ValueError(
                    "O campo 'Mora no Bairro' deve ser respondido com Sim ou Não.")

            # Cria a entidade Pesquisa com os dados do formulário
            nova_pesquisa = Pesquisa(
                nome_evento=self.entry_evento.get(),
                faixa_etaria=self.combo_faixa.get(),
                mora_no_bairro=bool_bairro,
                atividade_favorita=self.combo_atividade.get(),
                melhoria_sugerida=self.entry_melhoria.get(),
                frequencia=self.combo_frequencia.get(),
                nota_nps=val_nps
            )
            # Persistência
            self.repo.salvar(nova_pesquisa)
            messagebox.showinfo(
                "Sucesso", "Pesquisa salva com sucesso!", parent=self.janela_pesquisa)
            self.limpar_campos()

        except ValueError as e:
            # Exibe mensagem de erro para o usuário
            messagebox.showerror(
                "Erro", f"Ocorreu um erro ao salvar a pesquisa: {str(e)}", parent=self.janela_pesquisa)

    # =========================================================
    # Dashboard NPS
    # =========================================================
    def ver_dashboard_click(self):
        # Extensão II: filtra pelo evento escolhido na tela inicial
        'Abre o dashboard da pesquisa NPS do evento escolhido.'
        evento = self.combo_evento_dashboard.get()
        filtro_evento = None if evento == TODOS_EVENTOS else evento

        df = self.repo.buscar_todos(incluir_testes=self.var_incluir_testes.get(),
                                    nome_evento=filtro_evento)
        if df.empty:
            messagebox.showwarning("Vazio", "Nenhum dado cadastrado ainda!")
            return

        plt.figure(
            num="Painel de Gráficos - ONG IBIS - Esporte é Vida", figsize=(16, 9))
        plt.suptitle(f"Dashboard Estratégico: {evento} ({len(df)} respostas)",
                     fontsize=18, weight='bold', color="#1B5E20")
        plt.subplots_adjust(hspace=0.5, wspace=0.3)

        # --- SUPERIOR: pizzas ---

        # Gráfico 1: Faixa Etária, da criança ao adulto (verde escuro -> claro)
        faixas = df['faixa_etaria'].value_counts().reindex(
            ORDEM_FAIXA).dropna()
        self._pizza(plt.subplot(2, 3, 1), faixas,
                    TONS_VERDE, '1. Perfil Etário')

        # Gráfico 2: Origem do Público
        origem = df['mora_no_bairro'].map(
            {1: 'Mora no Bairro', 0: 'Não Mora no Bairro'}).value_counts()
        origem = origem.reindex(
            ['Mora no Bairro', 'Não Mora no Bairro']).dropna()
        self._pizza(plt.subplot(2, 3, 2), origem, [
                    TONS_VERDE[1], TONS_VERDE[3]], '2. Origem do Público')

        # Gráfico 3: O que melhorar? "Nada, está tudo ótimo" em verde; pedidos de melhoria em cinza
        melhorias = df['melhoria_sugerida'].value_counts()
        pedidos = melhorias.drop(RESPOSTA_POSITIVA, errors='ignore')
        if RESPOSTA_POSITIVA in melhorias:
            melhorias = melhorias.reindex(
                [RESPOSTA_POSITIVA] + list(pedidos.index))
            cores = [TONS_VERDE[1]] + TONS_CINZA[:len(pedidos)]
        else:
            cores = TONS_CINZA[:len(pedidos)]
        self._pizza(plt.subplot(2, 3, 3), melhorias,
                    cores, '3. O que melhorar?')

        # --- INFERIOR: barras ---

        # Gráfico 4: Atividades, da mais escolhida (verde escuro) para a menos escolhida
        atividades = df['atividade_favorita'].value_counts()
        self._barras(plt.subplot(2, 3, 4), atividades, TONS_VERDE[:len(atividades)],
                     '4. Atividades Favoritas', rotacao=45)

        # Gráfico 5: Fidelidade, de quem vem sempre (escuro) para a primeira vez (claro)
        frequencia = df['frequencia'].value_counts().reindex(
            ORDEM_FREQUENCIA).dropna()
        self._barras(plt.subplot(2, 3, 5), frequencia, [TONS_VERDE[0], TONS_VERDE[1], TONS_VERDE[2]],
                     '5. Fidelidade do Público', rotacao=45)

        # Gráfico 6: NPS. Notas 10 a 7 em verde (escuro -> claro); 0 a 6 (detratores) em cinza
        notas = df['nota_nps'].value_counts().sort_index()
        cores_nps = [self._cor_nota(int(nota)) for nota in notas.index]
        eixo_nps = plt.subplot(2, 3, 6)
        self._barras(eixo_nps, notas, cores_nps,
                     '6. Distribuição NPS (Satisfação)', rotacao=0)
        eixo_nps.set_xlabel('Nota (0-10)')

        plt.show()

    @staticmethod
    def _cor_nota(nota):
        'Nota 10 = verde mais escuro ... nota 7 = verde mais claro; 0 a 6 = cinza (detratores).'
        if nota >= 7:
            return TONS_VERDE[10 - nota]
        return TONS_CINZA[1]

    @staticmethod
    def _pizza(eixo, valores, cores, titulo):
        'Pizza com borda branca entre as fatias e texto legível sobre cada tom.'
        _, _, percentuais = eixo.pie(valores.values, labels=valores.index, colors=cores,
                                     autopct='%1.1f%%', startangle=90, counterclock=False,
                                     wedgeprops={"edgecolor": "white", "linewidth": 2})
        for texto, cor in zip(percentuais, cores):
            texto.set_color("white" if cor in CORES_ESCURAS else "#1B1B1B")
        eixo.set_title(titulo)

    @staticmethod
    def _barras(eixo, valores, cores, titulo, rotacao):
        'Barras com os tons escolhidos, grade discreta e o valor dentro de cada barra.'
        barras = eixo.bar([str(i) for i in valores.index], valores.values, color=cores,
                          edgecolor="white", linewidth=2)
        eixo.set_title(titulo)
        eixo.grid(axis='y', alpha=0.3)
        eixo.set_axisbelow(True)
        eixo.tick_params(axis='x', rotation=rotacao)
        for lado in ("top", "right"):
            eixo.spines[lado].set_visible(False)
        rotulos = eixo.bar_label(barras, label_type='center')
        for rotulo, cor in zip(rotulos, cores):
            rotulo.set_color("white" if cor in CORES_ESCURAS else "#1B1B1B")

    # =========================================================
    # Desenvolvimento (só aparece com --dev)
    # =========================================================

    def gerar_dados_fake(self):
        'Gera dados fake para testes (marcados como teste).'
        evento_txt = "Evento Teste Automático"

        for _ in range(50):
            pesquisa_fake = Pesquisa(
                nome_evento=evento_txt,
                faixa_etaria=random.choice(
                    ['Até 12 anos', '13 a 17 anos', '18 a 25 anos']),
                mora_no_bairro=random.choice([True, False]),
                atividade_favorita=random.choice(
                    ['Futebol / Futsal', 'Dança', 'Brincadeiras', 'Pintura de Rosto']),
                melhoria_sugerida=random.choice(
                    ['Organização / Horários', 'Bebedouro / Lanches', 'Materiais', 'Nada, está tudo ótimo']),
                frequencia=random.choice(
                    ['Primeira vez', 'Venho às vezes', 'Venho em todos']),
                nota_nps=random.randint(7, 10),
                is_teste=True  # Extensão II: dado fake fica fora do dashboard
            )
            self.repo.salvar(pesquisa_fake)

        messagebox.showinfo(
            "DEV Mode", f"50 pesquisas fake foram geradas para o evento: {evento_txt}!")
