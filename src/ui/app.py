import tkinter as tk
from tkinter import messagebox, ttk
import matplotlib.pyplot as plt
import random
from src.domain.entities import Pesquisa
from src.ui.orcamentos_window import JanelaOrcamentos
from src.ui.comparador_window import JanelaComparador

# Extensão II: opção da caixa de eventos que mostra todos juntos
TODOS_EVENTOS = "Todos os eventos"


class SistemaONGApp:
    def __init__(self, root, repository, modo_dev=False, repositorio_orcamentos=None):
        self.repo = repository
        self.repositorio_orcamentos = repositorio_orcamentos
        self.modo_dev = modo_dev
        self.root = root
        self.root.title("Sistema de Gestão - ONG IBIS - Esporte é Vida")
        self.root.geometry("420x480")

        'Inicializa os componentes da interface gráfica.'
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
        tk.Label(self.root, text="Sistema de Gestão", fg=cor_titulo).pack(pady=(0, 15))

        # --- Pesquisa NPS: coletar e visualizar ---
        # Os elementos de cada seção ficam num quadro e ocupam a mesma largura (fill="x")
        secao_nps = tk.Frame(self.root)
        secao_nps.pack()
        tk.Label(secao_nps, text="Pesquisa NPS", fg=cor_titulo, font=("Calibri", 11, "bold")).pack(pady=(0, 6))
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
        tk.Label(secao_compras, text="Compras", fg=cor_titulo, font=("Calibri", 11, "bold")).pack(pady=(0, 6))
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
        janela = tk.Toplevel(self.root)
        janela.title("Pesquisa NPS - ONG IBIS - Esporte é Vida")
        janela.geometry("600x480")
        self.janela_pesquisa = janela

        'Título'
        tk.Label(janela, text="Pesquisa NPS - ONG IBIS - Esporte é Vida",
                 font=("Calibri", 16, "bold")).pack(pady=15)

        frame = tk.Frame(janela)
        frame.pack(pady=5, padx=10)

        # --- Campos do formulário ---
        '1. Nome do Evento'
        tk.Label(frame, text="Nome do Evento Atual: ", font=(
            "Calibri", 10, "bold")).grid(row=0, column=0, sticky="e", pady=5)
        self.entry_evento = tk.Entry(frame, width=33)
        self.entry_evento.grid(row=0, column=1, pady=5)

        '2. Faixa Etária'
        tk.Label(frame, text="Faixa Etária: ", font=("Calibri", 10, "bold")).grid(
            row=1, column=0, sticky="e", pady=5)
        self.combo_faixa = ttk.Combobox(frame, values=[
            "Até 12 anos", "13 a 17 anos", "18 a 25 anos", "Acima de 25 anos"], state="readonly", width=30)
        self.combo_faixa.grid(row=1, column=1, pady=5)

        '3. Mora no Bairro'
        tk.Label(frame, text="Mora no Bairro?", font=("Calibri", 10, "bold")).grid(
            row=2, column=0, sticky="e", pady=5)
        self.combo_bairro = ttk.Combobox(
            frame, values=["Sim", "Não"], state="readonly", width=30)
        self.combo_bairro.grid(row=2, column=1, pady=5)

        '4. Atividade Favorita'
        tk.Label(frame, text="Atividade Favorita: ", font=(
            "Calibri", 10, "bold")).grid(row=3, column=0, sticky="e", pady=5)
        self.combo_atividade = ttk.Combobox(frame, values=[
            "Futebol / Futsal", "Dança", "Brincadeiras", "Pintura de Rosto"], state="readonly", width=30)
        self.combo_atividade.grid(row=3, column=1, pady=5)

        '5. Melhoria Sugerida'
        tk.Label(frame, text="Melhoria Sugerida: ", font=(
            "Calibri", 10, "bold")).grid(row=4, column=0, sticky="e", pady=5)
        self.entry_melhoria = ttk.Combobox(frame, values=[
            "Organização / Horários", "Bebedouro / Lanches", "Materiais", "Nada, está tudo ótimo"], state="readonly", width=30)
        self.entry_melhoria.grid(row=4, column=1, pady=5)

        '6. Frequência'
        tk.Label(frame, text="Frequência de Participação: ", font=(
            "Calibri", 10, "bold")).grid(row=5, column=0, sticky="e", pady=5)
        self.combo_frequencia = ttk.Combobox(frame, values=[
            "Primeira vez", "Venho às vezes", "Venho em todos"], state="readonly", width=30)
        self.combo_frequencia.grid(row=5, column=1, pady=5)

        '7. Nota NPS'
        tk.Label(frame, text="Nota NPS (0 a 10): ", font=(
            "Calibri", 10, "bold")).grid(row=6, column=0, sticky="e", pady=5)
        self.entry_nps = tk.Entry(frame, width=33)
        self.entry_nps.grid(row=6, column=1, pady=5)

        # --- Botão ---
        tk.Button(janela, text="Salvar Pesquisa", command=self.salvar_click, bg="#4CAF50", fg="white",
                  font=("Calibri", 10, "bold"), width=25).pack(pady=15)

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
            'Trata  o valor do campo NPS para garantir que seja um inteiro.'
            try:
                val_nps = int(self.entry_nps.get())
            except ValueError:
                raise ValueError("A nota NPS deve ser um número inteiro.")

            'Trata o valor do campo Mora no Bairro para booleano.'
            text_bairro = self.combo_bairro.get()
            if text_bairro == "Sim":
                bool_bairro = True
            elif text_bairro == "Não":
                bool_bairro = False
            else:
                raise ValueError(
                    "O campo 'Mora no Bairro' deve ser respondido com Sim ou Não.")

            'Cria a entidade Pesquisa com os dados do formulário.'
            nova_pesquisa = Pesquisa(
                nome_evento=self.entry_evento.get(),
                faixa_etaria=self.combo_faixa.get(),
                mora_no_bairro=bool_bairro,
                atividade_favorita=self.combo_atividade.get(),
                melhoria_sugerida=self.entry_melhoria.get(),
                frequencia=self.combo_frequencia.get(),
                nota_nps=val_nps
            )
            'Persistência'
            self.repo.salvar(nova_pesquisa)
            messagebox.showinfo(
                "Sucesso", "Pesquisa salva com sucesso!", parent=self.janela_pesquisa)
            self.limpar_campos()

        except ValueError as e:
            'Exibe mensagem de erro para o usuário.'
            messagebox.showerror(
                "Erro", f"Ocorreu um erro ao salvar a pesquisa: {str(e)}", parent=self.janela_pesquisa)

    # =========================================================
    # Dashboard NPS
    # =========================================================
    def ver_dashboard_click(self):
        # Extensão II: filtra pelo evento escolhido na tela inicial
        evento = self.combo_evento_dashboard.get()
        filtro_evento = None if evento == TODOS_EVENTOS else evento

        df = self.repo.buscar_todos(incluir_testes=self.var_incluir_testes.get(),
                                    nome_evento=filtro_evento)
        if df.empty:
            messagebox.showwarning("Vazio", "Nenhum dado cadastrado ainda!")
            return

        # Aumentamos o tamanho da janela para caber tudo
        plt.figure(
            num="Painel de Gráficos - ONG IBIS - Esporte é Vida", figsize=(16, 9))
        plt.suptitle(f"Dashboard Estratégico: {evento} ({len(df)} respostas)",
                     fontsize=18, weight='bold')

        # Ajuste de espaçamento entre os gráficos
        plt.subplots_adjust(hspace=0.5, wspace=0.3)

        # --- SUPERIOR ---

        # Gráfico 1: Faixa Etária (Pizza)
        plt.subplot(2, 3, 1)
        df['faixa_etaria'].value_counts().plot(kind='pie', autopct='%1.1f%%', colors=[
            '#66b3ff', '#78dc78', '#ff9999', '#cccccc'])
        plt.title('1. Perfil Etário')
        plt.ylabel('')

        # Gráfico 2: Origem (Pizza)
        plt.subplot(2, 3, 2)
        mapa_bairro = {
            1: 'Mora no Bairro',
            0: 'Não Mora no Bairro',
            'Sim': 'Mora no Bairro',
            'Não': 'Não Mora no Bairro'
        }
        nomes_bairro = df['mora_no_bairro'].map(
            mapa_bairro).fillna('Desconhecido')
        nomes_bairro.value_counts().plot(kind='pie', autopct='%1.1f%%',
                                         colors=['#66b3ff', "#78dc78"])
        plt.title('2. Origem do Público')
        plt.ylabel('')

        # Gráfico 3: Melhorias (Pizza)
        plt.subplot(2, 3, 3)
        df['melhoria_sugerida'].value_counts().plot(kind='pie', autopct='%1.1f%%', colors=[
            '#66b3ff', '#78dc78', '#ff9999', '#cccccc'])
        plt.title('3. O que melhorar?')
        plt.ylabel('')

        # --- INFERIOR ---

        # Gráfico 4: Atividades (Barras)
        ax1 = plt.subplot(2, 3, 4)
        df['atividade_favorita'].value_counts().plot(
            kind='bar', color='#66b3ff')
        ax1.set_title('4. Atividades Favoritas')
        ax1.set_xlabel('')
        ax1.grid(axis='y', alpha=0.3)
        ax1.tick_params(axis='x', rotation=45)
        ax1.bar_label(ax1.containers[0], label_type='center', padding=2)

        # Gráfico 5: Frequência (Barras)
        ax2 = plt.subplot(2, 3, 5)
        df['frequencia'].value_counts().plot(kind='bar', color='#78dc78')
        ax2.set_title('5. Fidelidade do Público')
        ax2.set_xlabel('')
        ax2.grid(axis='y', alpha=0.3)
        ax2.tick_params(axis='x', rotation=45)
        ax2.bar_label(ax2.containers[0], label_type='center', padding=2)

        # Gráfico 6: NPS (Barras)
        ax3 = plt.subplot(2, 3, 6)
        df['nota_nps'].value_counts().sort_index().plot(
            kind='bar', color='#ff9999')
        ax3.set_title('6. Distribuição NPS (Satisfação)')
        ax3.set_xlabel('Nota (0-10)')
        ax3.grid(axis='y', alpha=0.3)
        ax3.tick_params(axis='x', rotation=0)
        ax3.bar_label(ax3.containers[0], label_type='center', padding=2)

        plt.show()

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
