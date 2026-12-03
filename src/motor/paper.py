"""Motor de impressão A4 a preto e branco (versão do aluno e versão de soluções).

100% independente do conteúdo específico da Unidade 2: recebe os dicionários
do caso e da lição como parâmetros e gera HTML/PDF prontos para fotocópia P&B,
com corpo mínimo rigoroso de 12 pt em todos os elementos.
"""
from __future__ import annotations

import html
import re
import subprocess
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

CHROME_DEFAULT = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def _esc(text: Any) -> str:
    return html.escape(str(text or ""), quote=True)


def _sanitize_svg_for_bw_print(svg_markup: str) -> str:
    """Garante que qualquer SVG externo fica legível a P&B e sem texto < 12pt."""
    # Remove eventuais elementos <text> minúsculos decorativos dentro de retratos pequenos
    cleaned = re.sub(r"<text\b[^>]*>.*?</text>", "", svg_markup, flags=re.S | re.I)
    return cleaned


def _fallback_bw_portrait_svg(
    tracos: Mapping[str, Any],
    genero: str = "f",
    uid: str = "p",
) -> str:
    """Retrato vetorial paramétrico 100% P&B (linhas, tramas e silhueta clara)."""
    altura = str(tracos.get("altura", "alto"))
    is_alto = altura in ("alto", "alta")
    constituicao = str(tracos.get("constituicao", "magro"))
    cabelo_comp = str(tracos.get("cabelo_comprimento", "curto"))
    cabelo_forma = str(tracos.get("cabelo_forma", "liso"))
    cabelo_cor = str(tracos.get("cabelo_cor", "escuro"))
    oculos = bool(tracos.get("oculos", False))
    barba = bool(tracos.get("barba", False))
    bigode = bool(tracos.get("bigode", False))
    idade = str(tracos.get("idade", "novo"))

    pat_id = re.sub(r"[^a-zA-Z0-9_-]", "", uid) or "p"
    defs = (
        f'<defs>'
        f'<pattern id="h-{pat_id}" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<line x1="0" y1="0" x2="0" y2="5" stroke="#111" stroke-width="1.5"/>'
        f'</pattern>'
        f'<pattern id="d-{pat_id}" width="5" height="5" patternUnits="userSpaceOnUse">'
        f'<circle cx="2" cy="2" r="1" fill="#222"/>'
        f'</pattern>'
        f'</defs>'
    )

    # Preenchimento do cabelo a P&B consoante a cor:
    # escuro -> preto sólido; ruivo -> trama diagonal; louro/claro -> pontilhado/branco
    if cabelo_cor == "escuro":
        hair_fill = "#181818"
    elif cabelo_cor == "ruivo":
        hair_fill = f"url(#h-{pat_id})"
    elif cabelo_cor in ("louro", "claro"):
        hair_fill = f"url(#d-{pat_id})"
    else:
        hair_fill = "none"

    shoulder_w = 38 if constituicao == "forte" else (42 if constituicao in ("gordo", "gorda") else 30)
    head_y = 44 if is_alto else 50

    parts: List[str] = [defs]

    # Indicador visual discreto de altura (régua lateral sem texto pequeno)
    ruler_top = 10 if is_alto else 28
    parts.append(
        f'<line x1="10" y1="10" x2="10" y2="96" stroke="#888" stroke-width="1.2" stroke-dasharray="2 2"/>'
        f'<line x1="6" y1="{ruler_top}" x2="14" y2="{ruler_top}" stroke="#111" stroke-width="2.2"/>'
    )

    # Cabelo comprido ou rabo-de-cavalo atrás do rosto
    if cabelo_comp == "comprido":
        if cabelo_forma == "encaracolado":
            parts.append(
                f'<path d="M34 {head_y - 6} Q24 {head_y + 14} 30 {head_y + 34} '
                f'Q26 {head_y + 44} 36 {head_y + 46} L74 {head_y + 46} '
                f'Q84 {head_y + 44} 80 {head_y + 34} Q86 {head_y + 14} 76 {head_y - 6} Z" '
                f'fill="{hair_fill}" stroke="#111" stroke-width="2"/>'
            )
        elif cabelo_forma == "ondulado":
            parts.append(
                f'<path d="M35 {head_y - 6} C27 {head_y + 10}, 33 {head_y + 24}, 29 {head_y + 44} '
                f'L81 {head_y + 44} C77 {head_y + 24}, 83 {head_y + 10}, 75 {head_y - 6} Z" '
                f'fill="{hair_fill}" stroke="#111" stroke-width="2"/>'
            )
        else:
            parts.append(
                f'<path d="M35 {head_y - 6} L31 {head_y + 44} L79 {head_y + 44} L75 {head_y - 6} Z" '
                f'fill="{hair_fill}" stroke="#111" stroke-width="2"/>'
            )
    elif cabelo_comp == "rabo-de-cavalo":
        parts.append(
            f'<path d="M74 {head_y - 4} Q92 {head_y - 2} 89 {head_y + 22} '
            f'Q84 {head_y + 26} 78 {head_y + 12} Z" '
            f'fill="{hair_fill}" stroke="#111" stroke-width="2"/>'
        )

    # Ombros e pescoço
    parts.append(
        f'<path d="M{55 - shoulder_w} 102 Q{55 - shoulder_w} 78 47 74 L63 74 '
        f'Q{55 + shoulder_w} 78 {55 + shoulder_w} 102 Z" fill="#f4f4f4" stroke="#111" stroke-width="2.2"/>'
        f'<rect x="49" y="{head_y + 20}" width="12" height="10" fill="#fff" stroke="#111" stroke-width="1.8"/>'
    )

    # Orelhas e cabeça
    parts.append(
        f'<circle cx="34" cy="{head_y + 3}" r="4.5" fill="#fff" stroke="#111" stroke-width="1.8"/>'
        f'<circle cx="76" cy="{head_y + 3}" r="4.5" fill="#fff" stroke="#111" stroke-width="1.8"/>'
        f'<ellipse cx="55" cy="{head_y}" rx="20" ry="23" fill="#fff" stroke="#111" stroke-width="2.2"/>'
    )

    # Topo do cabelo (exceto careca)
    if cabelo_comp != "careca":
        if cabelo_forma == "encaracolado":
            parts.append(
                f'<path d="M34 {head_y - 4} Q32 {head_y - 18} 43 {head_y - 22} '
                f'Q50 {head_y - 29} 58 {head_y - 24} Q68 {head_y - 28} 74 {head_y - 18} '
                f'Q80 {head_y - 10} 76 {head_y - 4} Q66 {head_y - 13} 55 {head_y - 12} '
                f'Q44 {head_y - 13} 34 {head_y - 4} Z" '
                f'fill="{hair_fill}" stroke="#111" stroke-width="2"/>'
            )
        elif cabelo_forma == "ondulado":
            parts.append(
                f'<path d="M35 {head_y - 4} Q36 {head_y - 23} 55 {head_y - 24} '
                f'Q74 {head_y - 23} 75 {head_y - 4} Q65 {head_y - 14} 55 {head_y - 11} '
                f'Q45 {head_y - 14} 35 {head_y - 4} Z" '
                f'fill="{hair_fill}" stroke="#111" stroke-width="2"/>'
            )
        else:
            parts.append(
                f'<path d="M35 {head_y - 5} Q36 {head_y - 24} 55 {head_y - 24} '
                f'Q74 {head_y - 24} 75 {head_y - 5} L68 {head_y - 12} L42 {head_y - 12} Z" '
                f'fill="{hair_fill}" stroke="#111" stroke-width="2"/>'
            )
    else:
        # Brilho discreto de cabeça careca
        parts.append(
            f'<path d="M46 {head_y - 16} Q53 {head_y - 20} 61 {head_y - 17}" '
            f'fill="none" stroke="#555" stroke-width="1.5" stroke-linecap="round"/>'
        )

    # Sobrancelhas, olhos e nariz
    parts.append(
        f'<path d="M43 {head_y - 6} Q47 {head_y - 8} 51 {head_y - 6}" fill="none" stroke="#111" stroke-width="1.8" stroke-linecap="round"/>'
        f'<path d="M59 {head_y - 6} Q63 {head_y - 8} 67 {head_y - 6}" fill="none" stroke="#111" stroke-width="1.8" stroke-linecap="round"/>'
        f'<circle cx="47" cy="{head_y - 1}" r="2.3" fill="#111"/>'
        f'<circle cx="63" cy="{head_y - 1}" r="2.3" fill="#111"/>'
        f'<path d="M55 {head_y - 1} L53 {head_y + 6} L57 {head_y + 6}" fill="none" stroke="#111" stroke-width="1.6" stroke-linejoin="round"/>'
    )

    # Linhas de expressão suaves se meia-idade/velho
    if idade in ("de meia-idade", "velho", "velha"):
        parts.append(
            f'<line x1="45" y1="{head_y - 11}" x2="65" y2="{head_y - 11}" stroke="#555" stroke-width="1.1"/>'
        )

    # Óculos
    if oculos:
        parts.append(
            f'<rect x="40.5" y="{head_y - 5.5}" width="13" height="9" rx="2" fill="none" stroke="#111" stroke-width="2"/>'
            f'<rect x="56.5" y="{head_y - 5.5}" width="13" height="9" rx="2" fill="none" stroke="#111" stroke-width="2"/>'
            f'<line x1="53.5" y1="{head_y - 1.5}" x2="56.5" y2="{head_y - 1.5}" stroke="#111" stroke-width="2"/>'
            f'<line x1="35" y1="{head_y - 1}" x2="40.5" y2="{head_y - 1.5}" stroke="#111" stroke-width="1.6"/>'
            f'<line x1="69.5" y1="{head_y - 1.5}" x2="75" y2="{head_y - 1}" stroke="#111" stroke-width="1.6"/>'
        )

    # Barba / Bigode / Boca
    if barba:
        parts.append(
            f'<path d="M37 {head_y + 6} Q38 {head_y + 25} 55 {head_y + 26} Q72 {head_y + 25} 73 {head_y + 6} '
            f'Q66 {head_y + 14} 55 {head_y + 14} Q44 {head_y + 14} 37 {head_y + 6} Z" '
            f'fill="#222" stroke="#111" stroke-width="1.6"/>'
        )
    if bigode:
        parts.append(
            f'<path d="M46 {head_y + 10} Q51 {head_y + 7} 55 {head_y + 10} Q59 {head_y + 7} 64 {head_y + 10} '
            f'Q59 {head_y + 13} 55 {head_y + 11.5} Q51 {head_y + 13} 46 {head_y + 10} Z" '
            f'fill="#111" stroke="#111" stroke-width="1.2"/>'
        )
    parts.append(
        f'<path d="M49 {head_y + 14} Q55 {head_y + 18} 61 {head_y + 14}" '
        f'fill="none" stroke="{"#fff" if barba else "#111"}" stroke-width="1.7" stroke-linecap="round"/>'
    )

    return (
        f'<svg viewBox="0 0 104 104" role="img" aria-label="Retrato">'
        f'{"".join(parts)}</svg>'
    )


def _blank_drawing_guide_svg() -> str:
    """Guia pontilhada muito leve (apenas contorno de cabeça e ombros, sem pistas)."""
    return (
        '<svg viewBox="0 0 160 160" role="img" aria-label="Moldura para desenhar">'
        '<ellipse cx="80" cy="68" rx="34" ry="40" fill="none" stroke="#bbb" stroke-width="1.6" stroke-dasharray="4 4"/>'
        '<path d="M32 152 Q36 118 64 112 L96 112 Q124 118 128 152" fill="none" stroke="#bbb" stroke-width="1.6" stroke-dasharray="4 4"/>'
        '</svg>'
    )


def _portrait_svg(person: Mapping[str, Any], cores: Mapping[str, Any], uid: str) -> str:
    """Tenta usar src.motor.avatars em modo P&B; caso contrário usa o gerador vetorial P&B interno."""
    tracos = person.get("tracos", {})
    genero = str(person.get("genero", "f"))
    try:
        from . import avatars  # type: ignore

        for fn_name in (
            "render_suspect_svg",
            "render_avatar_svg",
            "gerar_avatar_svg",
            "avatar_svg",
            "draw_person_svg",
        ):
            fn = getattr(avatars, fn_name, None)
            if callable(fn):
                for kwargs in (
                    {"modo_pb": True, "cores": cores},
                    {"modo_pb": True},
                    {"bw": True, "cores": cores},
                    {"bw": True},
                    {"pb": True},
                ):
                    try:
                        out = fn(person, **kwargs)
                        if isinstance(out, str) and "<svg" in out:
                            return _sanitize_svg_for_bw_print(out)
                    except TypeError:
                        continue
                    except Exception:
                        break
    except Exception:
        pass
    return _fallback_bw_portrait_svg(tracos, genero=genero, uid=uid)


PAPER_CSS = r"""
@page {
  size: A4;
  margin: 0;
}
* {
  box-sizing: border-box;
}
html {
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
body {
  margin: 0;
  padding: 0;
  background: #e6e6e6;
  color: #111111;
  font-family: "Avenir Next", "Helvetica Neue", Helvetica, Arial, sans-serif;
  font-size: 12pt;
  line-height: 1.3;
}
@media print {
  body {
    background: #ffffff;
  }
  .folha {
    margin: 0 !important;
    box-shadow: none !important;
    break-after: page;
  }
  .folha:last-child {
    break-after: auto;
  }
}
.folha {
  width: 210mm;
  height: 297mm;
  margin: 6mm auto;
  padding: 9mm 12mm 8.5mm;
  background: #ffffff;
  position: relative;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.14);
}
.corpo {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  gap: 2.6mm;
}
p, ul, ol, h1, h2, h3, h4, figure {
  margin: 0;
}
/* Cabeçalho centrado em placa editorial P&B (estilo SG3, >= 12pt) */
.cabecalho-ficha {
  text-align: center;
  border: 1.1mm solid #000000;
  padding: 1.6mm 3.2mm 1.8mm;
  box-shadow: inset 0 0 0 0.7mm #ffffff, inset 0 0 0 1.05mm #000000;
  position: relative;
}
.cabecalho-ficha .escola {
  font-size: 12pt;
  font-weight: 700;
  letter-spacing: 0.02em;
}
.cabecalho-ficha .titulo-doc {
  font-family: "Iowan Old Style", "Palatino", Georgia, serif;
  font-size: 15pt;
  font-weight: 800;
  margin: 0.6mm 0 1mm;
}
.cabecalho-ficha .linha-aluno {
  font-size: 12pt;
  font-weight: 600;
  white-space: pre-wrap;
}
.carimbo-solucoes {
  display: inline-block;
  border: 0.8mm double #000000;
  background: #ffffff;
  color: #000000;
  font-size: 12pt;
  font-weight: 800;
  padding: 0.3mm 3mm;
  letter-spacing: 0.05em;
  margin-bottom: 0.8mm;
  transform: rotate(-1.5deg);
}
/* Topo compacto nas páginas seguintes */
.topo-pagina {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  border-bottom: 1.2pt solid #111111;
  padding-bottom: 1.2mm;
  font-size: 12pt;
  font-weight: 700;
}
/* Bloco do caso e da pista */
.bloco-caso {
  border: 0.5mm solid #000000;
  box-shadow: 0.9mm 0.9mm 0 #000000;
  border-radius: 1.6mm;
  padding: 1.9mm 3mm;
  background: #ffffff;
  font-size: 12pt;
  line-height: 1.28;
}
.bloco-caso .pista-destaque {
  margin-top: 1.2mm;
  padding-top: 1.2mm;
  border-top: 0.8pt dashed #444444;
}
/* Grelha dos 12 suspeitos (P&B) */
.grelha-suspeitos {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 2.1mm 2.4mm;
}
.cartao-suspeito {
  border: 1pt solid #111111;
  border-radius: 1.5mm;
  padding: 1.6mm 2mm;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  gap: 1.1mm;
  position: relative;
}
.cartao-suspeito.eliminado-prof {
  border-style: dashed;
  background: repeating-linear-gradient(
    -35deg,
    #ffffff 0,
    #ffffff 4.5mm,
    #ebebeb 4.5mm,
    #ebebeb 5.5mm
  );
}
.cartao-topo {
  display: flex;
  align-items: center;
  gap: 1.8mm;
}
.retrato-mini {
  width: 13.5mm;
  height: 13.5mm;
  border: 0.8pt solid #222222;
  border-radius: 1.2mm;
  background: #ffffff;
  flex: none;
  overflow: hidden;
}
.retrato-mini svg {
  display: block;
  width: 100%;
  height: 100%;
}
.suspeito-id {
  flex: 1;
  font-size: 12pt;
  font-weight: 800;
  line-height: 1.15;
}
.eliminado-prof .suspeito-id {
  text-decoration: line-through;
  text-decoration-thickness: 1.5pt;
}
.caixa-riscar {
  width: 5.4mm;
  height: 5.4mm;
  border: 1.1pt solid #111111;
  border-radius: 0.8mm;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12pt;
  font-weight: 800;
  background: #ffffff;
  flex: none;
}
.cartao-texto {
  font-size: 12pt;
  line-height: 1.21;
}
/* Quadro de apoio gramatical */
.apoio-gramatica {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 2.8mm;
}
.quadro-verbo {
  border: 1pt solid #222222;
  border-radius: 1.4mm;
  overflow: hidden;
}
.quadro-verbo .qv-titulo {
  background: #ededed;
  border-bottom: 0.9pt solid #222222;
  padding: 1mm 2.5mm;
  font-size: 12pt;
  font-weight: 800;
}
.quadro-verbo table {
  width: 100%;
  border-collapse: collapse;
  font-size: 12pt;
}
.quadro-verbo td {
  padding: 0.7mm 2.2mm;
  border-bottom: 0.5pt solid #cccccc;
  line-height: 1.22;
}
.quadro-verbo tr:last-child td {
  border-bottom: none;
}
/* Exercícios */
.exercicio {
  display: flex;
  flex-direction: column;
  gap: 1.6mm;
}
.ex-titulo {
  display: flex;
  align-items: center;
  gap: 2.2mm;
  font-family: "Iowan Old Style", "Palatino", Georgia, serif;
  font-size: 13.5pt;
  font-weight: 800;
  border-bottom: 0.45mm solid #000000;
  padding-bottom: 0.8mm;
}
.ex-num {
  width: 6.8mm;
  height: 6.8mm;
  border-radius: 50%;
  background: #111111;
  color: #ffffff;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12pt;
  font-weight: 800;
  flex: none;
}
.ex-instrucao {
  font-size: 12pt;
  font-style: italic;
  color: #222222;
}
/* Exercício escolha dupla */
.lista-frases {
  list-style: none;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 1.5mm;
}
.lista-frases li {
  font-size: 12pt;
  line-height: 1.42;
}
.par-opcoes {
  display: inline-block;
  border: 1pt solid #222222;
  border-radius: 1.2mm;
  padding: 0.2mm 2mm;
  margin: 0 0.8mm;
  background: #fafafa;
  font-weight: 700;
}
.opcao-certa {
  border: 1.4pt solid #111111;
  border-radius: 1mm;
  padding: 0 1.4mm;
  background: #e6e6e6;
  text-decoration: underline;
  text-decoration-thickness: 1.4pt;
  font-weight: 800;
}
.opcao-neutra {
  padding: 0 1mm;
}
/* Exercício associação */
.grelha-opcoes-assoc {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 1.6mm 2.5mm;
  border: 1pt solid #222222;
  border-radius: 1.4mm;
  padding: 1.8mm 2.5mm;
  background: #f7f7f7;
}
.item-opcao-assoc {
  font-size: 12pt;
  display: flex;
  align-items: center;
  gap: 1.6mm;
}
.letra-etiqueta {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 6.2mm;
  height: 6.2mm;
  border: 1pt solid #111111;
  border-radius: 1mm;
  background: #111111;
  color: #ffffff;
  font-size: 12pt;
  font-weight: 800;
  flex: none;
}
.lista-assoc {
  list-style: none;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 1.4mm;
}
.lista-assoc li {
  display: grid;
  grid-template-columns: 1fr 13mm;
  gap: 3mm;
  align-items: center;
  font-size: 12pt;
  line-height: 1.3;
  padding: 0.8mm 0;
  border-bottom: 0.5pt dotted #888888;
}
.caixa-letra {
  width: 12mm;
  height: 7.4mm;
  border: 1.2pt solid #111111;
  border-radius: 1.2mm;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  font-size: 12pt;
  font-weight: 800;
  background: #ffffff;
  justify-self: end;
}
/* Banco de palavras */
.caixa-banco {
  display: flex;
  flex-wrap: wrap;
  gap: 1.8mm 2.8mm;
  border: 1.1pt dashed #111111;
  border-radius: 1.4mm;
  padding: 1.6mm 2.8mm;
  background: #f7f7f7;
}
.palavra-banco {
  border: 0.9pt solid #222222;
  border-radius: 1mm;
  background: #ffffff;
  padding: 0.3mm 2.4mm;
  font-size: 12pt;
  font-weight: 700;
}
.lacuna {
  display: inline-block;
  min-width: 34mm;
  border-bottom: 1.2pt solid #111111;
  text-align: center;
  font-size: 12pt;
  font-weight: 800;
  padding: 0 1.5mm;
  min-height: 5.5mm;
  vertical-align: baseline;
}
/* Desenhar rosto */
.bloco-desenho {
  display: grid;
  grid-template-columns: 1fr 50mm;
  gap: 3.5mm;
  align-items: stretch;
}
.cartao-testemunha {
  border: 1pt solid #111111;
  border-radius: 1.4mm;
  padding: 2mm 2.8mm;
  background: #f8f8f8;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  gap: 2mm;
}
.lista-checks {
  list-style: none;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 1mm;
}
.lista-checks li {
  font-size: 12pt;
  line-height: 1.28;
}
.moldura-rosto {
  border: 1.4pt solid #111111;
  border-radius: 1.6mm;
  background: #ffffff;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: space-between;
  padding: 1.5mm;
}
.moldura-rosto .area-svg {
  width: 42mm;
  height: 42mm;
}
.moldura-rosto .area-svg svg {
  display: block;
  width: 100%;
  height: 100%;
}
.moldura-legenda {
  font-size: 12pt;
  font-weight: 700;
  text-align: center;
}
/* Eliminar suspeitos */
.linhas-eliminacao {
  display: flex;
  flex-direction: column;
  gap: 1.4mm;
}
.linha-elim {
  border-bottom: 1pt solid #333333;
  min-height: 7.2mm;
  display: flex;
  align-items: flex-end;
  padding-bottom: 0.7mm;
  font-size: 12pt;
}
.pergunta-final {
  margin-top: 1mm;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 3mm;
  border: 1.2pt solid #111111;
  border-radius: 1.4mm;
  padding: 1.4mm 2.8mm;
  background: #f5f5f5;
  font-size: 12pt;
  font-weight: 700;
}
/* Notas do professor */
.nota-prof {
  border-left: 3pt solid #111111;
  background: #eeeeee;
  padding: 1.2mm 2.4mm;
  font-size: 12pt;
  line-height: 1.24;
}
/* Rodapé */
.rodape {
  margin-top: auto;
  padding-top: 1.4mm;
  border-top: 0.8pt solid #444444;
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  font-size: 12pt;
  color: #222222;
}
"""


def _render_conjugation_support(licao: Mapping[str, Any]) -> str:
    """Extrai até 2 tabelas de conjugação dos slides da lição para apoio visual no papel."""
    slides = licao.get("slides_ensinar", [])
    tabelas: List[Mapping[str, Any]] = []
    if isinstance(slides, Sequence):
        for sl in slides:
            if isinstance(sl, Mapping) and isinstance(sl.get("tabela_conjugacao"), Mapping):
                tabelas.append(sl["tabela_conjugacao"])
    if not tabelas:
        return ""
    blocos: List[str] = []
    for tab in tabelas[:2]:
        verbo = _esc(str(tab.get("verbo", "")).upper())
        tempo = _esc(tab.get("tempo", ""))
        rows_html: List[str] = []
        for row in tab.get("linhas", []):
            pron = _esc(row.get("pronome", ""))
            forma = _esc(row.get("forma", ""))
            rows_html.append(f"<tr><td>{pron}</td><td><strong>{forma}</strong></td></tr>")
        blocos.append(
            f'<div class="quadro-verbo">'
            f'<div class="qv-titulo">Verbo {verbo} · {tempo}</div>'
            f'<table><tbody>{"".join(rows_html)}</tbody></table>'
            f'</div>'
        )
    return f'<div class="apoio-gramatica">{"".join(blocos)}</div>'


def _render_exercise(
    ex: Mapping[str, Any],
    cores: Mapping[str, Any],
    professor: bool,
) -> str:
    num = _esc(ex.get("numero", ""))
    titulo = _esc(ex.get("titulo_pt", ""))
    instrucao = _esc(ex.get("instrucao_pt", ""))
    tipo = str(ex.get("tipo", ""))
    nota_prof = str(ex.get("nota_professor_pt", "")).strip()

    head = (
        f'<div class="ex-titulo"><span class="ex-num">{num}</span><span>{titulo}</span></div>'
        f'<p class="ex-instrucao">{instrucao}</p>'
    )
    body = ""

    if tipo == "escolha_dupla":
        items_html: List[str] = []
        for item in ex.get("itens", []):
            al = _esc(item.get("alinea", ""))
            antes = _esc(item.get("antes_pt", ""))
            depois = _esc(item.get("depois_pt", ""))
            opcoes = list(item.get("opcoes", []))
            correta_idx = int(item.get("correta_indice", 0))
            rendered_ops: List[str] = []
            for idx, op in enumerate(opcoes):
                op_txt = _esc(op)
                if professor and idx == correta_idx:
                    rendered_ops.append(f'<span class="opcao-certa">✓ {op_txt}</span>')
                else:
                    rendered_ops.append(f'<span class="opcao-neutra">{op_txt}</span>')
            sep = " / ".join(rendered_ops)
            items_html.append(
                f'<li><strong>{al})</strong> {antes} <span class="par-opcoes">{sep}</span> {depois}</li>'
            )
        body = f'<ul class="lista-frases">{"".join(items_html)}</ul>'

    elif tipo == "associacao":
        ops_html: List[str] = []
        for op in ex.get("opcoes", []):
            letra = _esc(op.get("letra", ""))
            txt = _esc(op.get("texto_pt", ""))
            ops_html.append(
                f'<div class="item-opcao-assoc"><span class="letra-etiqueta">{letra}</span><span>{txt}</span></div>'
            )
        rows_html: List[str] = []
        for it in ex.get("itens", []):
            n_it = _esc(it.get("numero_item", ""))
            desc = _esc(it.get("descricao_pt", ""))
            ans = _esc(it.get("resposta_letra", "")) if professor else ""
            rows_html.append(
                f'<li><span><strong>{n_it}.</strong> {desc}</span>'
                f'<span class="caixa-letra">{ans}</span></li>'
            )
        body = (
            f'<div class="grelha-opcoes-assoc">{"".join(ops_html)}</div>'
            f'<ul class="lista-assoc">{"".join(rows_html)}</ul>'
        )

    elif tipo == "banco_palavras":
        palavras_html = "".join(
            f'<span class="palavra-banco">{_esc(p)}</span>' for p in ex.get("banco", [])
        )
        items_html = []
        for it in ex.get("itens", []):
            al = _esc(it.get("alinea", ""))
            antes = _esc(it.get("antes_pt", ""))
            depois = _esc(it.get("depois_pt", ""))
            ans = _esc(it.get("resposta_pt", "")) if professor else ""
            items_html.append(
                f'<li><strong>{al})</strong> {antes} <span class="lacuna">{ans}</span>{depois}</li>'
            )
        body = (
            f'<div class="caixa-banco">{palavras_html}</div>'
            f'<ul class="lista-frases">{"".join(items_html)}</ul>'
        )

    elif tipo == "desenhar_rosto":
        card_tit = _esc(ex.get("descricao_cartao_titulo_pt", ""))
        card_txt = _esc(ex.get("descricao_cartao_pt", ""))
        alvo = ex.get("retrato_alvo", {}) if isinstance(ex.get("retrato_alvo"), Mapping) else {}
        alvo_nome = _esc(alvo.get("nome", ""))
        mark = "☑" if professor else "☐"
        checks_html = "".join(
            f"<li><strong>{mark}</strong> {_esc(chk)}</li>"
            for chk in ex.get("lista_verificacao_aluno", [])
        )
        if professor and alvo:
            frame_svg = _portrait_svg(alvo, cores, uid="alvo-prof")
            legenda = f"Modelo: {alvo_nome}"
        else:
            frame_svg = _blank_drawing_guide_svg()
            legenda = f"Desenha aqui: {alvo_nome}"
        body = (
            f'<div class="bloco-desenho">'
            f'<div class="cartao-testemunha">'
            f'<div><strong>{card_tit}</strong><p style="margin-top:1mm">{card_txt}</p></div>'
            f'<ul class="lista-checks">{checks_html}</ul>'
            f'</div>'
            f'<div class="moldura-rosto">'
            f'<div class="area-svg">{frame_svg}</div>'
            f'<div class="moldura-legenda">{legenda}</div>'
            f'</div>'
            f'</div>'
        )

    elif tipo == "eliminar_suspeitos":
        n_linhas = int(ex.get("linhas_em_branco_aluno", 4))
        solucoes = list(ex.get("eliminados_solucao", []))
        linhas_html: List[str] = []
        for idx in range(n_linhas):
            if professor and idx < len(solucoes):
                sol = solucoes[idx]
                s_num = _esc(sol.get("numero", ""))
                s_nome = _esc(sol.get("nome", ""))
                s_mot = _esc(sol.get("motivo_curto_pt", ""))
                linhas_html.append(
                    f'<div class="linha-elim">'
                    f'<strong>{idx + 1}. N.º {s_num} · {s_nome}</strong>&nbsp;— {s_mot}'
                    f'</div>'
                )
            else:
                linhas_html.append(
                    f'<div class="linha-elim">'
                    f'<strong>{idx + 1}.</strong>&nbsp;N.º _____ · Nome: _____________________ — Motivo: _____________________________________'
                    f'</div>'
                )
        perg_final = _esc(ex.get("pergunta_final_pt", ""))
        resp_rest = _esc(ex.get("resposta_restantes", "")) if professor else ""
        body = (
            f'<div class="linhas-eliminacao">{"".join(linhas_html)}</div>'
            f'<div class="pergunta-final">'
            f'<span>{perg_final}</span>'
            f'<span class="caixa-letra">{resp_rest}</span>'
            f'</div>'
        )
    else:
        raise ValueError(f"Tipo de exercício não suportado em paper.py: {tipo!r}")

    nota_html = ""
    if professor and nota_prof:
        nota_html = f'<div class="nota-prof"><strong>Nota para o professor:</strong> {_esc(nota_prof)}</div>'

    return f'<section class="exercicio" data-exercicio="{num}">{head}{body}{nota_html}</section>'


def render_ficha_html(
    caso_data: Mapping[str, Any],
    licao: Mapping[str, Any],
    professor: bool = False,
) -> str:
    """Gera o documento HTML A4 completo (Aluno ou Professor/Soluções) a partir da fonte única."""
    caso_meta = caso_data["caso_meta"]
    pistas = caso_data["pistas"]
    suspeitos = caso_data["suspeitos"]
    cores = caso_data.get("cores", {})

    licao_num = int(licao.get("numero", 1))
    pista_num = int(licao.get("pista_numero", licao_num))
    pista_atual: Optional[Mapping[str, Any]] = None
    for p in pistas:
        if int(p.get("numero", 0)) == pista_num:
            pista_atual = p
            break

    cab = licao.get("cabecalho_ficha", {})
    escola = _esc(cab.get("escola", caso_meta.get("escola", "")))
    titulo_doc = _esc(cab.get("titulo_documento", licao.get("titulo_pt", "")))
    linha_aluno = _esc(cab.get("linha_aluno", ""))

    # ---------------- PÁGINA 1: CABEÇALHO + PISTA + QUADRO DOS 12 SUSPEITOS ----------------
    stamp = (
        '<div class="carimbo-solucoes">VERSÃO DO PROFESSOR · SOLUÇÕES</div>'
        if professor
        else ""
    )
    header_p1 = (
        f'<header class="cabecalho-ficha">'
        f'{stamp}'
        f'<div class="escola">{escola}</div>'
        f'<h1 class="titulo-doc">{titulo_doc}</h1>'
        f'<div class="linha-aluno">{linha_aluno}</div>'
        f'</header>'
    )

    pista_html = ""
    if pista_atual is not None:
        pista_html = (
            f'<div class="pista-destaque">'
            f'<strong>{_esc(pista_atual.get("titulo_pt", ""))}:</strong> '
            f'{_esc(pista_atual.get("fonte_pt", ""))} '
            f'<strong>{_esc(pista_atual.get("texto_pt", ""))}</strong>'
            f'</div>'
        )

    bloco_caso = (
        f'<div class="bloco-caso">'
        f'<div><strong>O caso — {_esc(caso_meta.get("titulo", ""))}</strong> · '
        f'{_esc(caso_meta.get("contexto_pt", ""))}</div>'
        f'{pista_html}'
        f'</div>'
    )

    eliminados_nesta_licao = set()
    if pista_atual is not None:
        eliminados_nesta_licao = set(pista_atual.get("eliminados_esperados", []))

    cards_html: List[str] = []
    for s in suspeitos:
        s_id = str(s.get("id", ""))
        s_num = _esc(s.get("numero", ""))
        s_nome = _esc(s.get("nome", ""))
        linhas_cartao = s.get("linhas_cartao", {})
        # Mostra apenas as linhas ensinadas até à lição atual (sem spoilers!)
        linhas_visiveis = [
            str(linhas_cartao[k])
            for k in range(1, licao_num + 1)
            if k in linhas_cartao
        ]
        texto_cartao = _esc(" ".join(linhas_visiveis))
        svg_retrato = _portrait_svg(s, cores, uid=s_id.lower())

        is_elim_prof = professor and (s_id in eliminados_nesta_licao)
        cls_extra = " eliminado-prof" if is_elim_prof else ""
        marca_caixa = "✕" if is_elim_prof else ""

        cards_html.append(
            f'<article class="cartao-suspeito{cls_extra}" data-suspeito="{_esc(s_id)}">'
            f'<div class="cartao-topo">'
            f'<div class="retrato-mini">{svg_retrato}</div>'
            f'<div class="suspeito-id">N.º {s_num}<br>{s_nome}</div>'
            f'<div class="caixa-riscar" title="Riscar suspeito">{marca_caixa}</div>'
            f'</div>'
            f'<p class="cartao-texto">{texto_cartao}</p>'
            f'</article>'
        )

    page_1_inner = (
        f'{header_p1}'
        f'{bloco_caso}'
        f'<div class="grelha-suspeitos">{"".join(cards_html)}</div>'
    )

    # ---------------- PÁGINAS DE EXERCÍCIOS (AGRUPADAS POR pagina_sugerida) ----------------
    exercicios = list(licao.get("exercicios_ficha", []))
    grupos: Dict[int, List[Mapping[str, Any]]] = {}
    for ex in exercicios:
        pag = int(ex.get("pagina_sugerida", 1))
        grupos.setdefault(pag, []).append(ex)

    exercise_pages_inner: List[str] = []
    for idx_grupo, pag_key in enumerate(sorted(grupos.keys())):
        topo = (
            f'<div class="topo-pagina">'
            f'<span>{_esc(licao.get("titulo_pt", ""))} · Ficha de trabalho'
            f'{" (SOLUÇÕES)" if professor else ""}</span>'
            f'<span>{_esc(caso_meta.get("disciplina", ""))}</span>'
            f'</div>'
        )
        partes_pag: List[str] = [topo]
        if idx_grupo == 0:
            apoio = _render_conjugation_support(licao)
            if apoio:
                partes_pag.append(apoio)
        for ex in grupos[pag_key]:
            partes_pag.append(_render_exercise(ex, cores, professor=professor))
        exercise_pages_inner.append("".join(partes_pag))

    all_pages = [page_1_inner] + exercise_pages_inner
    total_pages = len(all_pages)
    rodape_esq = f"{_esc(escola)} · {_esc(caso_meta.get('disciplina', ''))}"
    if professor:
        rodape_esq += " · SOLUÇÕES"

    folhas_html: List[str] = []
    for i, inner in enumerate(all_pages, start=1):
        folhas_html.append(
            f'<section class="folha" data-pagina="{i}">'
            f'<div class="corpo">{inner}</div>'
            f'<footer class="rodape">'
            f'<span>{rodape_esq}</span>'
            f'<span>Página {i} / {total_pages}</span>'
            f'</footer>'
            f'</section>'
        )

    doc_title = str(licao.get("titulo_pt", "Ficha")) + (" — Soluções" if professor else " — Ficha do Aluno")
    return (
        f'<!doctype html>\n<html lang="pt-PT">\n<head>\n'
        f'<meta charset="utf-8">\n'
        f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<title>{_esc(doc_title)}</title>\n'
        f'<style>{PAPER_CSS}</style>\n'
        f'</head>\n<body>\n'
        f'{"".join(folhas_html)}\n'
        f'</body>\n</html>\n'
    )


def html_to_pdf(
    html_path: Path,
    pdf_path: Path,
    chrome_path: str = CHROME_DEFAULT,
    user_data_dir: Optional[Path] = None,
) -> Path:
    """Converte um ficheiro HTML local em PDF A4 via Google Chrome headless."""
    import tempfile

    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    tmp_base = "/tmp" if Path("/tmp").is_dir() else None
    with tempfile.TemporaryDirectory(dir=tmp_base, prefix="chrome-pdf-") as prof_dir:
        udir = str(user_data_dir or prof_dir)
        subprocess.run(
            [
                chrome_path,
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                "--disable-dev-shm-usage",
                f"--user-data-dir={udir}",
                "--no-pdf-header-footer",
                "--allow-file-access-from-files",
                "--virtual-time-budget=6000",
                "--run-all-compositor-stages-before-draw",
                f"--print-to-pdf={pdf_path}",
                html_path.resolve().as_uri(),
            ],
            check=True,
            capture_output=True,
            timeout=90,
        )
    return pdf_path


def build_paper_pdfs(
    caso_data: Mapping[str, Any],
    licao: Mapping[str, Any],
    output_dir: Path,
    chrome_path: str = CHROME_DEFAULT,
    prefix: str = "ficha",
) -> Tuple[Path, Path]:
    """Gera PDF A4 sincronizado para o aluno e para o professor a partir da fonte única."""
    import tempfile

    output_dir.mkdir(parents=True, exist_ok=True)
    aluno_pdf_path = output_dir / f"{prefix}-aluno.pdf"
    solucoes_pdf_path = output_dir / f"{prefix}-solucoes.pdf"

    tmp_base = "/tmp" if Path("/tmp").is_dir() else None
    with tempfile.TemporaryDirectory(dir=tmp_base, prefix="ficha-u2-") as tmp_dir:
        tmp_root = Path(tmp_dir)
        aluno_html_path = tmp_root / "ficha-aluno.html"
        solucoes_html_path = tmp_root / "ficha-solucoes.html"
        aluno_html_path.write_text(
            render_ficha_html(caso_data, licao, professor=False), encoding="utf-8"
        )
        solucoes_html_path.write_text(
            render_ficha_html(caso_data, licao, professor=True), encoding="utf-8"
        )
        html_to_pdf(aluno_html_path, aluno_pdf_path, chrome_path=chrome_path)
        html_to_pdf(solucoes_html_path, solucoes_pdf_path, chrome_path=chrome_path)

    return aluno_pdf_path, solucoes_pdf_path
