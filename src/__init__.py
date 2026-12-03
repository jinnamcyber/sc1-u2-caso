"""Pacote de conteúdo do caso «Quem levou a mochila da Mei?» (SC1 APOIO U2 — Lições 1 a 6)."""
from .caso import (
    CASO_META,
    CONSTRUTOR_PESSOA,
    CORES_U2,
    GUIA_PERSONAGEM,
    PISTAS,
    SUSPEITOS,
    avaliar_pista_nos_tracos,
    filtrar_suspeitos,
    resolver_ate_licao,
)
from .consulta_u2 import CONSULTA_U2
from .licao1 import LICAO_1
from .licoes2_3 import LICAO_2, LICAO_3
from .licoes4_6 import LICAO_4, LICAO_5, LICAO_6

LICOES = [LICAO_1, LICAO_2, LICAO_3, LICAO_4, LICAO_5, LICAO_6]

__all__ = [
    "CASO_META",
    "CONSULTA_U2",
    "CONSTRUTOR_PESSOA",
    "CORES_U2",
    "GUIA_PERSONAGEM",
    "LICAO_1",
    "LICAO_2",
    "LICAO_3",
    "LICAO_4",
    "LICAO_5",
    "LICAO_6",
    "LICOES",
    "PISTAS",
    "SUSPEITOS",
    "avaliar_pista_nos_tracos",
    "filtrar_suspeitos",
    "resolver_ate_licao",
]
