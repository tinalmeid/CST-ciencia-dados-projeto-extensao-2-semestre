from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class Pesquisa:
    'Entidade que representa a pesquisa realizada pela ONG no evento.'
    id: Optional[int] = None
    nome_evento: Optional[str] = None
    faixa_etaria: Optional[str] = None
    mora_no_bairro: Optional[bool] = None
    atividade_favorita: Optional[str] = None
    melhoria_sugerida: Optional[str] = None
    frequencia: Optional[str] = None
    nota_nps: Optional[int] = None
    data_registro: Optional[datetime] = None
    is_teste: bool = False

    'Trata a inicializacao da dataclass. '
    'Transforma data_registro em formato string.'

    def __post_init__(self):
        if self.data_registro is None:
            self.data_registro = datetime.now().strftime("%Y-%m-%d")

    def validar(self):
        'Valida os atributos da entidade Pesquisa (Invariant)'
        if not self.nome_evento:
            raise ValueError("O nome do Evento é obrigatório.")

        if not self.faixa_etaria or not self.atividade_favorita:
            raise ValueError(
                "Campos obrigatórios (Faixa Etária ou Atividade Favorita) estão vazios.")

        if not isinstance(self.mora_no_bairro, bool):
            raise ValueError(
                "O campo 'Mora no Bairro' deve ser respondido com Sim ou Não.")

        if not self.frequencia or not self.melhoria_sugerida:
            raise ValueError(
                "Campos obrigatórios (Frequência ou Melhoria Sugerida) estão vazios.")

        if not isinstance(self.nota_nps, int):
            raise ValueError("A nota NPS deve ser um número inteiro.")

        if not (0 <= self.nota_nps <= 10):
            raise ValueError("A nota NPS deve estar entre 0 e 10.")

# =============================================================
# EXTENSÃO II: Orçamentos de Fornecedores
# =============================================================


# Itens orçados coma ONG, com a unidade padronizada no nome,
# para todos os fornecedores serem comparados na mesma unidade de medida.
ITENS_ORCAMENTO = [
    "Cachorro-quente (unidade)",
    "Pastel (unidade)",
    "Bolo (fatia)",
    "Sanduíche natural (unidade)",
    "Suco (litro)",
    "Refrigerante (garrafa 2 L)",
    "Água mineral (fardo 12 x 500 ml)",
    "Copo descartável 200 ml (pacote 100)",
    "Tinta guache (pote 250 ml)",
    "Tinta pintura de rosto (kit 6 potes)",
    "Pincel (pacote 4 un.)",
    "Bola de futebol (unidade)",
    "Colete esportivo (unidade)",
]


@dataclass
class Orcamento:
    'Entidade que representa um orçamento recebido de um fornecedor.'
    'Entidade que representa um orçamento recebido de um fornecedor.'
    id: Optional[int] = None
    fornecedor: Optional[str] = None
    item: Optional[str] = None
    preco_unitario: Optional[float] = None
    frete: Optional[float] = None              # taxa para ENTREGAR
    prazo_entrega_dias: Optional[int] = None
    quantidade_minima: int = 0                 # 0 = não tem mínimo
    # True = voluntários podem buscar sem frete
    aceita_retirada: bool = True
    data_registro: Optional[str] = None

    def __post_init__(self):
        'Preenche a data de registro automaticamente.'
        if self.data_registro is None:
            self.data_registro = datetime.now().strftime("%Y-%m-%d")

    def validar(self):
        'Valida os atributos do Orçamento (Invariant).'
        if not self.fornecedor:
            raise ValueError("O nome do fornecedor é obrigatório.")

        if not self.item:
            raise ValueError("O item é obrigatório.")

        if not isinstance(self.preco_unitario, (int, float)) or self.preco_unitario <= 0:
            raise ValueError("O preço unitário deve ser maior que zero.")

        if not isinstance(self.frete, (int, float)) or self.frete < 0:
            raise ValueError("O frete deve ser zero ou maior.")

        if not isinstance(self.prazo_entrega_dias, int) or self.prazo_entrega_dias < 0:
            raise ValueError(
                "O prazo de entrega deve ser um número inteiro de dias (zero ou maior).")

        if not isinstance(self.quantidade_minima, int) or self.quantidade_minima < 0:
            raise ValueError(
                "A quantidade mínima deve ser um número inteiro (zero ou maior).")

        if not isinstance(self.aceita_retirada, bool):
            raise ValueError("O campo 'Aceita retirada' deve ser Sim ou Não.")
