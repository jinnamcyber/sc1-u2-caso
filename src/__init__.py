"""Dados do caso e das lições para SC1 APOIO Unidade 2: O caso da mochila."""
from __future__ import annotations

from .caso import (
    CASO_META,
    CONSTRUTOR_PESSOA,
    CORES_U2,
    GUIA_PERSONAGEM,
    PISTAS,
    SUSPEITOS,
    filtrar_suspeitos,
    resolver_ate_licao,
)
from .licao1 import LICAO_1

LICOES = [LICAO_1]

__all__ = [
    "CASO_META",
    "CONSTRUTOR_PESSOA",
    "CORES_U2",
    "GUIA_PERSONAGEM",
    "PISTAS",
    "SUSPEITOS",
    "LICAO_1",
    "LICOES",
    "filtrar_suspeitos",
    "resolver_ate_licao",
]
