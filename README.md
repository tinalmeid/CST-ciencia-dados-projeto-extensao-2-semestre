# 🏟️ Sistema de Gestão para ONG IBIS - Esporte é Vida

[![Quality Gate Status](https://sonarcloud.io/api/project_badges/measure?project=tinalmeid_CST-ciencia-dados-projeto-extensao-2-semestre&metric=alert_status)](https://sonarcloud.io/dashboard?id=tinalmeid_CST-ciencia-dados-projeto-extensao-2-semestre)
[![Coverage](https://sonarcloud.io/api/project_badges/measure?project=tinalmeid_CST-ciencia-dados-projeto-extensao-2-semestre&metric=coverage)](https://sonarcloud.io/dashboard?id=tinalmeid_CST-ciencia-dados-projeto-extensao-2-semestre)
[![Maintainability Rating](https://sonarcloud.io/api/project_badges/measure?project=tinalmeid_CST-ciencia-dados-projeto-extensao-2-semestre&metric=sqale_rating)](https://sonarcloud.io/dashboard?id=tinalmeid_CST-ciencia-dados-projeto-extensao-2-semestre)
[![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
[![Architecture](https://img.shields.io/badge/Architecture-DDD%20Lite-orange)](https://en.wikipedia.org/wiki/Domain-driven_design)

## 📋 Sobre o Projeto

Software desenvolvido nos **Projetos de Extensão em Ciência de Dados** (CST em Ciência de Dados) com a **ONG IBIS - Esporte é Vida**, que realiza eventos esportivos e de lazer gratuitos para crianças e famílias em Timóteo/MG.

| Versão | Projeto de Extensão | Programa | O que o sistema faz |
| --- | --- | --- | --- |
| **v1.0.0** | Extensão I | Inovação e Empreendedorismo | Coleta da pesquisa de satisfação (NPS) e dashboard do público |
| **v2.0.0** | Extensão II | Contexto à Comunidade | Apoio à **decisão de compra**: previsão de demanda e comparação de orçamentos por **valor, frete e prazo** |

Na Extensão II, o sistema responde a duas perguntas da ONG antes de cada evento:

- **Quanto comprar?** Previsão a partir do público esperado e do consumo de referência da ONG
- **De quem comprar?** Comparação dos orçamentos de fornecedores locais pelo custo total (preço + frete), prazo de entrega e quantidade mínima

## 📈 Resultados com dados reais

Cenário: próximo evento previsto para **13/12/2026**, com **55 pessoas** e retirada pelos voluntários.

| Comparação | Valor |
| --- | --- |
| Plano de compras montado pela ONG | R$ 1.769,00 |
| **Plano de compras recomendado pelo sistema** | **R$ 1.719,00** |
| Economia em relação ao plano da ONG | **R$ 50,00 por evento** (R$ 300,00/ano em 6 eventos) |
| Economia em relação à 2ª opção de cada item | **R$ 110,00 por evento** (R$ 660,00/ano em 6 eventos) |

Com entrega em vez de retirada, o frete muda a ordem dos fornecedores: o único fornecedor com frete grátis passa a ser competitivo, e em compras pequenas o frete chega a dobrar o custo de um item.

**Base de dados:** 259 respostas reais de 6 eventos de 2026 e 32 orçamentos de 9 fornecedores locais.

## 📸 Demonstração

### Tela inicial

![Tela inicial](images/tela_menu.png)

### Pesquisa NPS

![Pesquisa NPS](images/tela_pesquisa.png)

### Dashboard NPS

![Dashboard NPS](images/tela_dashboard_nps.png)

### Cadastro de orçamentos

![Orçamentos](images/tela_orcamentos.png)

### Comparador de compras (farol)

![Comparador](images/tela_comparador.png)

### Plano de compras do evento (lista por fornecedor)

![Plano de compras](images/tela_plano_compras.png)

### Dashboard de compras

![Dashboard de compras](images/tela_dashboard_compras.png)

## 📊 Funcionalidades

### Pesquisa NPS (Extensão I, evoluída na Extensão II)

- ✅ Cadastro da pesquisa de satisfação, com validação das regras de negócio
- ✅ Dashboard com 6 gráficos, filtrado por evento, na identidade visual da ONG
- ✅ NPS em tons de verde (notas 7 a 10) e cinza (detratores, 0 a 6)
- ✅ Importação das respostas reais do formulário (CSV), sem duplicação

### Compras (Extensão II)

- ✅ Cadastro de orçamentos: fornecedor, item, preço, frete, prazo, quantidade mínima e retirada
- ✅ **Previsão de demanda:** público esperado × consumo de referência (materiais reutilizáveis não aumentam com o público)
- ✅ **Comparador com farol:** 🟢 melhor opção · 🟠 atende, mas é mais caro · 🔴 não entrega a tempo · ⚪ não se aplica
- ✅ **Plano de compras do evento:** lista de compras agrupada por fornecedor, com subtotais e a economia de cada item
- ✅ **Dashboard de compras:** melhor opção × 2ª opção e dispersão de preços entre fornecedores
- ✅ Importação dos orçamentos (CSV), sem duplicação

### Qualidade

- ✅ 60 testes unitários executados automaticamente antes da abertura do sistema (Quality Gate local)
- ✅ Pipeline no GitHub Actions com testes, cobertura e análise do SonarCloud a cada push
- ✅ Modo desenvolvedor (`--dev`) com dados de teste separados dos dados reais

## 🚀 Tecnologias e Arquitetura

O projeto segue princípios de **Clean Code** e uma arquitetura baseada em **DDD (Domain-Driven Design)** simplificado:

- **Linguagem:** Python 3.10+
- **Interface (UI):** Tkinter (nativo)
- **Banco de Dados:** SQLite
- **Análise de Dados:** Pandas, NumPy e Matplotlib
- **Qualidade:** Unittest, Coverage, SonarCloud e GitHub Actions

### Estrutura de Camadas

1. **Domain Layer:** regras de negócio (entidades `Pesquisa` e `Orcamento`; previsão, comparação, farol e plano de compras)
2. **Infrastructure Layer:** persistência no SQLite (padrão `Repository`), migração do banco e importação de CSV
3. **UI Layer:** interface gráfica, que apenas chama as regras do domínio
4. **Tests:** testes das camadas de domínio e infraestrutura

As regras de negócio ficam no domínio e são testadas **sem banco nem tela**. Por isso a pasta `src/ui` fica fora da medição de cobertura.

## 🛠️ Como Executar

### Pré-requisitos

- Python 3.10 ou superior instalado

### Instalação

1. Clone o repositório:

    ```bash
    git clone https://github.com/tinalmeid/CST-ciencia-dados-projeto-extensao-2-semestre.git
    ```

2. Entre na pasta:

    ```bash
    cd CST-ciencia-dados-projeto-extensao-2-semestre
    ```

3. Crie e ative um ambiente virtual (recomendado):

    ```bash
    python -m venv .venv
    .venv\Scripts\activate          # Windows
    source .venv/bin/activate       # Linux/Mac
    ```

4. Instale as dependências:

    ```bash
    pip install pandas matplotlib
    ```

### Carga dos dados (opcional)

Os dados reais da ONG **não ficam no repositório** (LGPD). Quem tiver os arquivos coloca-os na pasta `dados/` e roda:

```bash
python importar_eventos.py       # respostas da pesquisa: dados/pesquisas_eventos_2026.csv
python importar_orcamentos.py    # orçamentos: dados/orcamentos_2026.csv
```

Rodar de novo não duplica: o que já está no banco é ignorado.

| Arquivo | Colunas |
| --- | -- |
| `pesquisas_eventos_2026.csv` | nome_evento, data_evento, faixa_etaria, mora_no_bairro, atividade_favorita, melhoria_sugerida, frequencia, nota_nps |
| `orcamentos_2026.csv` | fornecedor, item, preco_unitario, frete, prazo_entrega_dias, quantidade_minima, aceita_retirada |

### Execução

```bash
python main.py          # versão da ONG
python main.py --dev    # modo desenvolvedor: gera dados de teste, que ficam fora dos dashboards
```

_Os testes unitários rodam automaticamente antes da abertura da janela. Se algum falhar, o sistema não abre._

Para rodar só os testes:

```bash
python -m unittest discover -s tests -t .
```

## 📂 Estrutura do Projeto

```text
CST-ciencia-dados-projeto-extensao-2-semestre/
│
├── src/
│   ├── domain/
│   │   ├── entities.py            # Entidades Pesquisa e Orcamento (regras de validação)
│   │   └── compras.py             # Previsão, comparação, farol e plano de compras
│   ├── infra/
│   │   ├── repository.py          # Repositório das pesquisas (com migração do banco)
│   │   ├── orcamento_repository.py# Repositório dos orçamentos
│   │   └── importador.py          # Importação das respostas da pesquisa (CSV)
│   └── ui/
│       ├── app.py                 # Tela inicial, pesquisa NPS e dashboard NPS
│       ├── orcamentos_window.py   # Cadastro de orçamentos
│       ├── comparador_window.py   # Comparador de compras e plano do evento
│       └── dashboard_compras.py   # Gráficos de compras
│
├── tests/                         # Testes unitários (60)
├── images/                        # Telas usadas neste README
├── dados/                         # Dados reais da ONG (fora do Git)
├── importar_eventos.py            # Carga das respostas da pesquisa
├── importar_orcamentos.py         # Carga dos orçamentos
├── main.py                        # Ponto de entrada (testes + interface)
└── sonar-project.properties       # Configuração do SonarCloud
```

## 🔒 Dados e LGPD

- O banco `dados_ong_ibis.db` e a pasta `dados/` **não são versionados** (`.gitignore`)
- A pesquisa é anônima: não há nome, endereço nem contato
- Parte do público tem menos de 18 anos, e só a faixa etária é registrada

## 🧭 Limitações e próximos passos

- Novas perguntas na pesquisa: bairro, lanche preferido e intenção de ir ao próximo evento
- Regras de fornecedor por valor do pedido (pedido mínimo em R$, frete grátis acima de um valor)
- Frete consolidado por fornecedor quando há entrega (hoje é somado por item)
- Prazo em dias úteis (hoje é considerado em dias corridos)
- Previsão por modelo estatístico, usando o histórico de público dos eventos

**Desenvolvido por:** Cristina de Almeida
