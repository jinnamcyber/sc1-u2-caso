"""Pacote `src.motor` — motor reutilizável e agnóstico para unidades baseadas em casos.

Módulos:
- `avatars`: retratos vetoriais SVG (ecrã a cores, impressão P&B e construtor de corpo inteiro)
- `audio`: síntese e cache offline PT-PT (`say -v Joana` + AAC `.m4a` + reserva Web Speech)
- `screen`: aplicação HTML standalone de projeção em sala (5 modos, zero escrita, zero rede)
- `paper`: fichas A4 imprimíveis a preto e branco (versão do aluno e versão de soluções)
"""
from __future__ import annotations

from . import audio, avatars, screen

__all__ = ["audio", "avatars", "screen"]
