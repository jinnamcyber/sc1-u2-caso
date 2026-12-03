"""Motor agnóstico de retratos vetoriais (SVG), figura completa e personagem-guia.

100% independente de dados fixos da unidade: recebe dicionários de traços e
paletas e gera SVG limpo tanto a cores (ecrã / projetor) como a preto-e-branco
seguro para fotocópia (fichas A4), além do gerador JS em tempo real para o
modo interativo «Montar uma pessoa».
"""
from __future__ import annotations

import hashlib
import html
from typing import Any, Mapping, Optional

SKIN_PALETTE = {
    "claro": ("#F9DEC9", "#E5BEA0"),
    "clara": ("#F9DEC9", "#E5BEA0"),
    "medio": ("#EBC19D", "#CF9E76"),
    "media": ("#EBC19D", "#CF9E76"),
    "moreno": ("#C68E65", "#A16D47"),
    "morena": ("#C68E65", "#A16D47"),
    "escuro": ("#8D5B3C", "#6B4128"),
    "escura": ("#8D5B3C", "#6B4128"),
}

HAIR_PALETTE = {
    "preto": "#1E242E",
    "escuro": "#202632",
    "castanho": "#6B4226",
    "louro": "#E8C55A",
    "loiro": "#E8C55A",
    "claro": "#EDD27A",
    "ruivo": "#C85228",
    "cinzento": "#9AA3AF",
    "grisalho": "#9AA3AF",
    "branco": "#E5E8EE",
    "nenhum": "none",
}

EYE_PALETTE = {
    "castanhos": "#5C3A21",
    "castanho": "#5C3A21",
    "pretos": "#1D222B",
    "escuros": "#1D222B",
    "azuis": "#1D6FA5",
    "azul": "#1D6FA5",
    "verdes": "#2F855A",
    "verde": "#2F855A",
    "cinzentos": "#64748B",
}

DEFAULT_CLOTH_HEX = {
    "preto": "#262A2E",
    "branco": "#F8F9FA",
    "vermelho": "#D9383A",
    "encarnado": "#D9383A",
    "cinzento": "#868E96",
    "castanho": "#795548",
    "amarelo": "#F59F00",
    "verde": "#2F9E44",
    "azul": "#1C7ED6",
    "cor-de-rosa": "#E64980",
    "cor de laranja": "#F76707",
}


def _clean_token(val: Any, default: str = "") -> str:
    if val is None:
        return default
    if isinstance(val, bool):
        return "sim" if val else "nao"
    s = str(val).strip().lower()
    for a, b in (
        ("á", "a"), ("à", "a"), ("â", "a"), ("ã", "a"),
        ("é", "e"), ("ê", "e"), ("í", "i"),
        ("ó", "o"), ("ô", "o"), ("õ", "o"),
        ("ú", "u"), ("ç", "c"),
    ):
        s = s.replace(a, b)
    return s


def _resolve_color_hex(name: str, cores: Optional[Mapping[str, Any]] = None, fallback: str = "#1C7ED6") -> str:
    key = (name or "").strip().lower()
    if cores and key in cores and isinstance(cores[key], Mapping):
        hx = cores[key].get("hex")
        if isinstance(hx, str) and hx.startswith("#"):
            return hx
    return DEFAULT_CLOTH_HEX.get(key, fallback)


def normalize_traits(raw: Mapping[str, Any] | None) -> dict[str, Any]:
    """Normaliza traços de suspeito/personagem para chaves canónicas."""
    if not raw:
        raw = {}
    sub: dict[str, Any] = {}
    for k in ("tracos", "visual", "traits", "aparencia", "retrato"):
        if isinstance(raw.get(k), Mapping):
            sub.update(raw[k])
    merged = {**raw, **sub}

    gen_raw = _clean_token(merged.get("genero") or merged.get("sexo"), "f")
    genero = "m" if gen_raw.startswith("m") else "f"

    alt_raw = _clean_token(merged.get("altura"), "alto")
    if "baix" in alt_raw:
        altura = "baixo"
    elif "alt" in alt_raw:
        altura = "alto"
    else:
        altura = "medio"

    corp_raw = _clean_token(merged.get("constituicao") or merged.get("corpo"), "magro")
    if "fort" in corp_raw:
        corpo = "forte"
    elif "gord" in corp_raw:
        corpo = "gordo"
    elif "magr" in corp_raw:
        corpo = "magro"
    else:
        corpo = "medio"

    id_raw = _clean_token(merged.get("idade"), "novo")
    if "velh" in id_raw:
        idade = "velho"
    elif "meia" in id_raw:
        idade = "meia-idade"
    else:
        idade = "novo"

    pele_raw = _clean_token(merged.get("pele_tom") or merged.get("pele"), "")
    if not pele_raw and merged.get("moreno") is True:
        pele = "moreno"
    elif "moren" in pele_raw:
        pele = "moreno"
    elif "clar" in pele_raw:
        pele = "claro"
    else:
        pele = "medio"

    cab_comp_raw = _clean_token(merged.get("cabelo_comprimento") or merged.get("cabelo_compr"), "curto")
    if "careca" in cab_comp_raw or merged.get("careca") is True:
        cabelo_compr = "careca"
    elif "rabo" in cab_comp_raw or "cavalo" in cab_comp_raw:
        cabelo_compr = "rabo-de-cavalo"
    elif "comprid" in cab_comp_raw:
        cabelo_compr = "comprido"
    else:
        cabelo_compr = "curto"

    cab_forma_raw = _clean_token(merged.get("cabelo_forma") or merged.get("cabelo_tipo"), "liso")
    if "encaracolad" in cab_forma_raw or "caraco" in cab_forma_raw:
        cabelo_forma = "encaracolado"
    elif "ondulad" in cab_forma_raw:
        cabelo_forma = "ondulado"
    else:
        cabelo_forma = "liso"

    cab_cor_raw = _clean_token(merged.get("cabelo_cor"), "escuro")
    if "ruiv" in cab_cor_raw:
        cabelo_cor = "ruivo"
    elif "lour" in cab_cor_raw or "loir" in cab_cor_raw:
        cabelo_cor = "louro"
    elif "clar" in cab_cor_raw:
        cabelo_cor = "claro"
    elif "castanh" in cab_cor_raw:
        cabelo_cor = "castanho"
    elif "grisalh" in cab_cor_raw or "cinzent" in cab_cor_raw:
        cabelo_cor = "grisalho"
    else:
        cabelo_cor = "escuro"

    olh_raw = _clean_token(merged.get("olhos"), "castanhos")
    if "azu" in olh_raw:
        olhos = "azuis"
    elif "verd" in olh_raw:
        olhos = "verdes"
    elif "pret" in olh_raw or "escur" in olh_raw:
        olhos = "pretos"
    else:
        olhos = "castanhos"

    oc_val = merged.get("oculos", False)
    oculos = bool(oc_val) if isinstance(oc_val, bool) else (_clean_token(oc_val) not in ("", "nao", "false", "0"))

    pelos = _clean_token(merged.get("pelos_faciais"), "")
    barba = bool(merged.get("barba", False)) or ("barba" in pelos)
    bigode = bool(merged.get("bigode", False)) or ("bigode" in pelos)

    casaco_cor = str(merged.get("casaco_cor") or "").strip().lower()
    camisola_cor = str(merged.get("camisola_cor") or merged.get("roupa_cor") or merged.get("cor_roupa") or "azul").strip().lower()

    return {
        "id": str(merged.get("id") or merged.get("numero") or ""),
        "nome": str(merged.get("nome") or ""),
        "genero": genero,
        "altura": altura,
        "corpo": corpo,
        "idade": idade,
        "pele": pele,
        "cabelo_compr": cabelo_compr,
        "cabelo_forma": cabelo_forma,
        "cabelo_cor": cabelo_cor,
        "olhos": olhos,
        "oculos": oculos,
        "barba": barba,
        "bigode": bigode,
        "casaco_cor": casaco_cor,
        "camisola_cor": camisola_cor,
    }


def _uid_for(traits: Mapping[str, Any], bw: bool, extra: str = "") -> str:
    raw = repr(sorted(traits.items())) + f"|bw={bw}|{extra}"
    return "u" + hashlib.md5(raw.encode("utf-8")).hexdigest()[:7]


def render_avatar_svg(
    suspect_or_traits: Mapping[str, Any] | None = None,
    *,
    bw: bool = False,
    modo_pb: bool = False,
    pb: bool = False,
    cores: Optional[Mapping[str, Any]] = None,
    size: Optional[int] = None,
    show_height_ruler: bool = True,
    blank_face: bool = False,
    uid: str = "",
    extra_class: str = "",
) -> str:
    """Gera retrato vetorial quadrado (viewBox 0 0 180 180) legível em ecrã e A4 P&B."""
    is_bw = bool(bw or modo_pb or pb)
    t = normalize_traits(suspect_or_traits)
    u = uid or _uid_for(t, is_bw, "blank" if blank_face else "")

    ink = "#141A24"
    bg = "#FFFFFF" if is_bw else "#F4F7FB"
    border_col = "#222222" if is_bw else "#CBD5E1"

    # Altura visível pela posição vertical + régua discreta à esquerda
    dy = {"alto": -8, "medio": 0, "baixo": 11}[t["altura"]]
    shoulder_rx = {"magro": 44, "medio": 52, "forte": 62, "gordo": 64}[t["corpo"]]
    head_rx = {"magro": 31, "medio": 34, "forte": 35, "gordo": 39}[t["corpo"]]
    head_ry = {"magro": 39, "medio": 39, "forte": 39, "gordo": 40}[t["corpo"]]
    neck_w = {"magro": 17, "medio": 20, "forte": 26, "gordo": 25}[t["corpo"]]

    cx = 94 if show_height_ruler else 90
    cy = 88 + dy
    sy = cy + 55

    if is_bw:
        skin_fill = {"claro": "#FFFFFF", "medio": "#F8F8F8", "moreno": "#ECECEC"}.get(t["pele"], "#FFFFFF")
        skin_shadow = "#D4D4D4"
    else:
        skin_fill, skin_shadow = SKIN_PALETTE.get(t["pele"], SKIN_PALETTE["medio"])

    defs = [
        f'<clipPath id="{u}-clip"><rect x="3" y="3" width="174" height="174" rx="12"/></clipPath>',
        f'<pattern id="{u}-ruivo" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(40)">'
        f'<rect width="6" height="6" fill="#F3F3F3"/><line x1="0" y1="0" x2="0" y2="6" stroke="{ink}" stroke-width="1.8"/></pattern>',
        f'<pattern id="{u}-louro" width="6" height="6" patternUnits="userSpaceOnUse">'
        f'<rect width="6" height="6" fill="#FFFFFF"/><circle cx="3" cy="3" r="1.05" fill="#444"/></pattern>',
    ]

    hcol = t["cabelo_cor"]
    if is_bw:
        if hcol in ("escuro", "preto", "castanho"):
            hair_fill = "#181C22"
            hair_hi = "#FFFFFF"
        elif hcol == "ruivo":
            hair_fill = f"url(#{u}-ruivo)"
            hair_hi = ink
        else:
            hair_fill = f"url(#{u}-louro)"
            hair_hi = ink
    else:
        hair_fill = HAIR_PALETTE.get(hcol, "#202632")
        hair_hi = "#FFFBEB" if hcol in ("louro", "claro") else "#64748B"

    camisola_hex = "#FFFFFF" if is_bw else _resolve_color_hex(t["camisola_cor"], cores, "#1C7ED6")
    casaco_hex = "#EBEBEB" if is_bw else (_resolve_color_hex(t["casaco_cor"], cores, "") if t["casaco_cor"] else "")

    parts: list[str] = [
        f'<rect x="3" y="3" width="174" height="174" rx="12" fill="{bg}" stroke="{border_col}" stroke-width="2"/>'
    ]

    if show_height_ruler and not blank_face:
        rcol = "#666666" if is_bw else "#94A3B8"
        parts.append(f'<line x1="15" y1="18" x2="15" y2="162" stroke="{rcol}" stroke-width="1.4" stroke-dasharray="3 2"/>')
        tick_y = 26 if t["altura"] == "alto" else (44 if t["altura"] == "medio" else 62)
        parts.append(f'<line x1="9" y1="{tick_y}" x2="21" y2="{tick_y}" stroke="{ink}" stroke-width="2.6"/>')

    parts.append(f'<g clip-path="url(#{u}-clip)">')

    # Cabelo comprido ou rabo-de-cavalo atrás do rosto
    if not blank_face:
        compr = t["cabelo_compr"]
        forma = t["cabelo_forma"]
        if compr == "comprido":
            bw_w = head_rx + 10
            bot_y = sy + 24
            top_y = cy - head_ry + 4
            if forma == "liso":
                parts.append(
                    f'<path d="M{cx - bw_w},{cy - 6} C{cx - bw_w - 2},{cy - 38} {cx + bw_w + 2},{cy - 38} {cx + bw_w},{cy - 6} '
                    f'L{cx + bw_w + 4},{bot_y} L{cx - bw_w - 4},{bot_y} Z" fill="{hair_fill}" stroke="{ink}" stroke-width="2.2"/>'
                )
            elif forma == "ondulado":
                parts.append(
                    f'<path d="M{cx - bw_w},{cy - 8} C{cx - bw_w},{top_y - 10} {cx + bw_w},{top_y - 10} {cx + bw_w},{cy - 8} '
                    f'Q{cx + bw_w + 8},{cy + 12} {cx + bw_w + 2},{cy + 30} Q{cx + bw_w + 9},{cy + 48} {cx + bw_w + 3},{bot_y} '
                    f'L{cx - bw_w - 3},{bot_y} Q{cx - bw_w - 9},{cy + 48} {cx - bw_w - 2},{cy + 30} '
                    f'Q{cx - bw_w - 8},{cy + 12} {cx - bw_w},{cy - 8} Z" fill="{hair_fill}" stroke="{ink}" stroke-width="2.2"/>'
                )
            else:
                for ox in (-bw_w + 2, bw_w - 2):
                    for oy in (-8, 10, 28, 46):
                        parts.append(f'<circle cx="{cx + ox}" cy="{cy + oy}" r="13" fill="{hair_fill}" stroke="{ink}" stroke-width="2"/>')
                parts.append(f'<rect x="{cx - bw_w + 2}" y="{cy - 14}" width="{(bw_w - 2) * 2}" height="74" fill="{hair_fill}"/>')
        elif compr == "rabo-de-cavalo":
            px = cx + head_rx + 2
            py = cy - 12
            parts.append(
                f'<path d="M{px},{py} C{px + 24},{py - 7} {px + 30},{py + 22} {px + 19},{py + 48} '
                f'C{px + 10},{py + 38} {px + 5},{py + 18} {px - 2},{py + 7} Z" '
                f'fill="{hair_fill}" stroke="{ink}" stroke-width="2.2" stroke-linejoin="round"/>'
            )
            band_col = "#FFFFFF" if is_bw else "#E64980"
            parts.append(f'<rect x="{px - 3}" y="{py - 3}" width="7" height="11" rx="3" fill="{band_col}" stroke="{ink}" stroke-width="1.8"/>')

    # Ombros / Casaco + Camisola interior
    ls = cx - shoulder_rx
    rs = cx + shoulder_rx
    outer_fill = casaco_hex if casaco_hex else camisola_hex
    parts.append(
        f'<path d="M{ls - 6},182 L{ls},{sy + 6} Q{ls + 8},{sy - 10} {cx - neck_w // 2 - 4},{sy - 11} '
        f'L{cx + neck_w // 2 + 4},{sy - 11} Q{rs - 8},{sy - 10} {rs},{sy + 6} L{rs + 6},182 Z" '
        f'fill="{outer_fill}" stroke="{ink}" stroke-width="2.3" stroke-linejoin="round"/>'
    )
    if casaco_hex and not blank_face:
        # Mostrar a camisola interior ao centro e as lapelas do casaco
        parts.append(
            f'<polygon points="{cx - 15},{sy - 10} {cx + 15},{sy - 10} {cx + 10},182 {cx - 10},182" '
            f'fill="{camisola_hex}" stroke="{ink}" stroke-width="1.9"/>'
            f'<polyline points="{cx - 16},{sy - 10} {cx - 25},{sy + 14} {cx - 11},{sy + 21}" fill="none" stroke="{ink}" stroke-width="2" stroke-linejoin="round"/>'
            f'<polyline points="{cx + 16},{sy - 10} {cx + 25},{sy + 14} {cx + 11},{sy + 21}" fill="none" stroke="{ink}" stroke-width="2" stroke-linejoin="round"/>'
        )
    elif not blank_face:
        parts.append(f'<path d="M{cx - 15},{sy - 10} Q{cx},{sy + 3} {cx + 15},{sy - 10}" fill="none" stroke="{ink}" stroke-width="2.2"/>')

    # Pescoço
    parts.append(
        f'<path d="M{cx - neck_w // 2},{cy + 29} L{cx - neck_w // 2},{sy - 6} '
        f'Q{cx},{sy + 3} {cx + neck_w // 2},{sy - 6} L{cx + neck_w // 2},{cy + 29} Z" '
        f'fill="{skin_fill}" stroke="{ink}" stroke-width="2"/>'
    )
    if not is_bw:
        parts.append(f'<path d="M{cx - neck_w // 2 + 1},{cy + 34} Q{cx},{cy + 41} {cx + neck_w // 2 - 1},{cy + 34}" fill="none" stroke="{skin_shadow}" stroke-width="2.6"/>')

    # Orelhas + Rosto
    parts.append(
        f'<ellipse cx="{cx - head_rx - 3}" cy="{cy + 3}" rx="6" ry="10" fill="{skin_fill}" stroke="{ink}" stroke-width="2"/>'
        f'<ellipse cx="{cx + head_rx + 3}" cy="{cy + 3}" rx="6" ry="10" fill="{skin_fill}" stroke="{ink}" stroke-width="2"/>'
        f'<ellipse cx="{cx}" cy="{cy}" rx="{head_rx}" ry="{head_ry}" fill="{skin_fill}" stroke="{ink}" stroke-width="2.3"/>'
    )

    if blank_face:
        parts.append(
            f'<line x1="{cx - head_rx + 6}" y1="{cy - 2}" x2="{cx + head_rx - 6}" y2="{cy - 2}" stroke="#CBD5E1" stroke-width="1.3" stroke-dasharray="4 4"/>'
            f'<line x1="{cx}" y1="{cy - head_ry + 7}" x2="{cx}" y2="{cy + head_ry - 7}" stroke="#CBD5E1" stroke-width="1.3" stroke-dasharray="4 4"/>'
        )
    else:
        # Barba (queixo e maxilar)
        if t["barba"]:
            by = cy + 7
            beard_fill = "#22262E" if (is_bw or hcol == "nenhum") else (hair_fill if hair_fill != "none" else "#2B303A")
            parts.append(
                f'<path d="M{cx - head_rx + 2},{by} '
                f'Q{cx - head_rx + 1},{cy + head_ry + 4} {cx},{cy + head_ry + 5} '
                f'Q{cx + head_rx - 1},{cy + head_ry + 4} {cx + head_rx - 2},{by} '
                f'L{cx + head_rx - 8},{by + 4} Q{cx + 16},{cy + 24} {cx + 13},{cy + 16} '
                f'L{cx - 13},{cy + 16} Q{cx - 16},{cy + 24} {cx - head_rx + 8},{by + 4} Z" '
                f'fill="{beard_fill}" stroke="{ink}" stroke-width="2" stroke-linejoin="round"/>'
            )

        ey = cy - 4
        ex_off = 13
        parts.append(
            f'<path d="M{cx - ex_off - 7},{ey - 9} Q{cx - ex_off},{ey - 13} {cx - ex_off + 6},{ey - 9}" fill="none" stroke="{ink}" stroke-width="2.2" stroke-linecap="round"/>'
            f'<path d="M{cx + ex_off - 6},{ey - 9} Q{cx + ex_off},{ey - 13} {cx + ex_off + 7},{ey - 9}" fill="none" stroke="{ink}" stroke-width="2.2" stroke-linecap="round"/>'
        )
        eye_col = "#FFFFFF" if is_bw else EYE_PALETTE.get(t["olhos"], "#5C3A21")
        for sgn in (-1, 1):
            ex = cx + sgn * ex_off
            parts.append(f'<ellipse cx="{ex}" cy="{ey}" rx="6.2" ry="4.8" fill="#FFFFFF" stroke="{ink}" stroke-width="1.8"/>')
            parts.append(f'<circle cx="{ex}" cy="{ey}" r="3.3" fill="{eye_col}" stroke="{ink}" stroke-width="1.2"/>')
            parts.append(f'<circle cx="{ex}" cy="{ey}" r="1.6" fill="{ink}"/>')
            parts.append(f'<circle cx="{ex + 1.1}" cy="{ey - 1.1}" r="0.9" fill="#FFFFFF"/>')

        if t["idade"] in ("meia-idade", "velho"):
            lcol = "#52525B" if is_bw else "#8B6B52"
            parts.append(
                f'<line x1="{cx - 11}" y1="{cy - 21}" x2="{cx + 11}" y2="{cy - 21}" stroke="{lcol}" stroke-width="1.4" stroke-linecap="round"/>'
                f'<line x1="{cx - ex_off - 8}" y1="{ey - 2}" x2="{cx - ex_off - 12}" y2="{ey - 4}" stroke="{lcol}" stroke-width="1.4" stroke-linecap="round"/>'
                f'<line x1="{cx + ex_off + 8}" y1="{ey - 2}" x2="{cx + ex_off + 12}" y2="{ey - 4}" stroke="{lcol}" stroke-width="1.4" stroke-linecap="round"/>'
            )

        parts.append(
            f'<path d="M{cx},{ey + 3} L{cx - 3},{cy + 9} Q{cx},{cy + 11} {cx + 3},{cy + 9}" '
            f'fill="none" stroke="{ink}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        )

        my = cy + 21
        if t["barba"]:
            parts.append(f'<ellipse cx="{cx}" cy="{my}" rx="9" ry="4" fill="{skin_fill}"/>')
        parts.append(f'<path d="M{cx - 8},{my - 1} Q{cx},{my + 4.5} {cx + 8},{my - 1}" fill="none" stroke="{ink}" stroke-width="2" stroke-linecap="round"/>')

        if t["bigode"]:
            mmy = cy + 14.5
            mst_fill = "#1E242E" if (is_bw or hcol == "nenhum") else (hair_fill if hair_fill != "none" else "#202632")
            parts.append(
                f'<path d="M{cx},{mmy - 2} C{cx - 6},{mmy - 4.5} {cx - 15},{mmy + 1} {cx - 17},{mmy + 4.5} '
                f'C{cx - 10},{mmy + 5.5} {cx - 4},{mmy + 2.5} {cx},{mmy + 1.8} '
                f'C{cx + 4},{mmy + 2.5} {cx + 10},{mmy + 5.5} {cx + 17},{mmy + 4.5} '
                f'C{cx + 15},{mmy + 1} {cx + 6},{mmy - 4.5} {cx},{mmy - 2} Z" '
                f'fill="{mst_fill}" stroke="{ink}" stroke-width="1.6" stroke-linejoin="round"/>'
            )

        if t["oculos"]:
            lens = "none" if is_bw else "rgba(219,234,254,0.3)"
            parts.append(
                f'<rect x="{cx - ex_off - 10}" y="{ey - 8.5}" width="19.5" height="15.5" rx="4.5" fill="{lens}" stroke="{ink}" stroke-width="2.5"/>'
                f'<rect x="{cx + ex_off - 9.5}" y="{ey - 8.5}" width="19.5" height="15.5" rx="4.5" fill="{lens}" stroke="{ink}" stroke-width="2.5"/>'
                f'<path d="M{cx - ex_off + 9.5},{ey - 2} Q{cx},{ey - 4.5} {cx + ex_off - 9.5},{ey - 2}" fill="none" stroke="{ink}" stroke-width="2.4"/>'
                f'<line x1="{cx - head_rx - 1}" y1="{ey - 2}" x2="{cx - ex_off - 10}" y2="{ey - 2}" stroke="{ink}" stroke-width="2.1"/>'
                f'<line x1="{cx + ex_off + 10}" y1="{ey - 2}" x2="{cx + head_rx + 1}" y2="{ey - 2}" stroke="{ink}" stroke-width="2.1"/>'
            )

        compr = t["cabelo_compr"]
        forma = t["cabelo_forma"]
        top_y = cy - head_ry
        if compr == "careca":
            sh_col = "#666666" if is_bw else "#FFFFFF"
            parts.append(f'<path d="M{cx - 14},{top_y + 9} Q{cx - 4},{top_y + 4} {cx + 8},{top_y + 7}" fill="none" stroke="{sh_col}" stroke-width="2.1" stroke-linecap="round"/>')
        elif forma == "encaracolado":
            for ccx, ccy, cr in (
                (cx - 26, top_y + 15, 10),
                (cx - 16, top_y + 6, 11),
                (cx - 3, top_y + 2, 12),
                (cx + 10, top_y + 4, 11),
                (cx + 22, top_y + 11, 10),
                (cx + 29, top_y + 20, 8.5),
                (cx - 30, top_y + 22, 8.5),
            ):
                parts.append(f'<circle cx="{ccx}" cy="{ccy}" r="{cr}" fill="{hair_fill}" stroke="{ink}" stroke-width="2"/>')
            for ccx, ccy in ((cx - 14, top_y + 7), (cx, top_y + 3), (cx + 14, top_y + 7)):
                parts.append(f'<path d="M{ccx - 3.5},{ccy} A3.5,3.5 0 1,1 {ccx + 3.5},{ccy}" fill="none" stroke="{hair_hi}" stroke-width="1.4" stroke-linecap="round"/>')
        elif forma == "ondulado":
            parts.append(
                f'<path d="M{cx - head_rx - 2},{cy - 7} '
                f'C{cx - head_rx - 4},{top_y - 9} {cx + head_rx + 4},{top_y - 9} {cx + head_rx + 2},{cy - 7} '
                f'Q{cx + 20},{top_y + 18} {cx + 9},{top_y + 12} '
                f'Q{cx - 2},{top_y + 20} {cx - 13},{top_y + 12} '
                f'Q{cx - 24},{top_y + 19} {cx - head_rx - 2},{cy - 7} Z" '
                f'fill="{hair_fill}" stroke="{ink}" stroke-width="2.2" stroke-linejoin="round"/>'
                f'<path d="M{cx - 20},{top_y + 7} Q{cx - 9},{top_y + 2} {cx + 2},{top_y + 7} Q{cx + 13},{top_y + 12} {cx + 22},{top_y + 7}" '
                f'fill="none" stroke="{hair_hi}" stroke-width="1.5" stroke-linecap="round"/>'
            )
        elif compr == "rabo-de-cavalo":
            parts.append(
                f'<path d="M{cx - head_rx - 1},{cy - 7} '
                f'C{cx - head_rx - 2},{top_y - 8} {cx + head_rx + 2},{top_y - 8} {cx + head_rx + 1},{cy - 7} '
                f'Q{cx + 15},{top_y + 12} {cx},{top_y + 10} Q{cx - 15},{top_y + 12} {cx - head_rx - 1},{cy - 7} Z" '
                f'fill="{hair_fill}" stroke="{ink}" stroke-width="2.2"/>'
            )
        else:
            parts.append(
                f'<path d="M{cx - head_rx - 2},{cy - 6} '
                f'C{cx - head_rx - 3},{top_y - 9} {cx + head_rx + 3},{top_y - 9} {cx + head_rx + 2},{cy - 6} '
                f'L{cx + 15},{top_y + 14} L{cx + 9},{top_y + 8} L{cx - 20},{top_y + 15} Z" '
                f'fill="{hair_fill}" stroke="{ink}" stroke-width="2.2" stroke-linejoin="round"/>'
                f'<line x1="{cx - 14}" y1="{top_y + 6}" x2="{cx + 8}" y2="{top_y + 4}" stroke="{hair_hi}" stroke-width="1.5" stroke-linecap="round"/>'
            )

    parts.append("</g>")

    wh = f' width="{size}" height="{size}"' if size else ""
    cls = f' class="avatar-svg {extra_class.strip()}"' if extra_class else ' class="avatar-svg"'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 180"{wh}{cls} role="img" aria-label="{html.escape(t["nome"] or "Retrato")}">'
        f'<defs>{"".join(defs)}</defs>'
        f'{"".join(parts)}'
        f"</svg>"
    )


def render_guide_svg(
    guia: Mapping[str, Any] | None = None,
    *,
    mood: str = "normal",
    size: int = 76,
    bw: bool = False,
    cores: Optional[Mapping[str, Any]] = None,
) -> str:
    """Desenha a personagem-guia a partir do dicionário `guia` (ex.: repórter escolar com bloco de notas)."""
    g = guia or {}
    vis = g.get("visual", {}) if isinstance(g.get("visual"), Mapping) else {}
    label = str(g.get("nome") or "Guia")
    t = normalize_traits({**g, **vis})

    ink = "#141A24"
    skin, _ = ("#FFFFFF", "#DDD") if bw else SKIN_PALETTE.get(t["pele"], SKIN_PALETTE["medio"])
    hair = "#1E242E" if bw else HAIR_PALETTE.get(t["cabelo_cor"], "#202632")
    coat = "#F4F4F5" if bw else _resolve_color_hex(str(vis.get("roupa_cor") or "verde"), cores, "#2F9E44")
    eye_c = "#141A24" if bw else EYE_PALETTE.get(t["olhos"], "#5C3A21")

    mouth = (
        f'<ellipse cx="54" cy="68" rx="4.5" ry="4.5" fill="{ink}"/>'
        if mood == "falar"
        else f'<path d="M46,66 Q54,73 62,66" fill="none" stroke="{ink}" stroke-width="2.3" stroke-linecap="round"/>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="{size}" height="{size}" '
        f'class="guide-svg" role="img" aria-label="{html.escape(label)}">'
        f'<circle cx="60" cy="60" r="55" fill="{"#FFFFFF" if bw else "#ECFDF5"}" stroke="{ink}" stroke-width="2.4"/>'
        # Casaco/camisola de repórter
        f'<path d="M20,108 Q26,82 43,79 L65,79 Q82,82 88,108 Z" fill="{coat}" stroke="{ink}" stroke-width="2.3" stroke-linejoin="round"/>'
        f'<polygon points="43,79 54,94 38,94" fill="#FFFFFF" stroke="{ink}" stroke-width="1.8"/>'
        f'<polygon points="65,79 54,94 70,94" fill="#FFFFFF" stroke="{ink}" stroke-width="1.8"/>'
        # Pescoço e rosto
        f'<rect x="48" y="69" width="12" height="12" fill="{skin}" stroke="{ink}" stroke-width="1.9"/>'
        f'<ellipse cx="31" cy="56" rx="5" ry="8.5" fill="{skin}" stroke="{ink}" stroke-width="2"/>'
        f'<ellipse cx="77" cy="56" rx="5" ry="8.5" fill="{skin}" stroke="{ink}" stroke-width="2"/>'
        f'<ellipse cx="54" cy="55" rx="22" ry="24" fill="{skin}" stroke="{ink}" stroke-width="2.3"/>'
        # Cabelo curto ondulado
        f'<path d="M31,50 C29,26 79,25 77,50 Q67,40 57,43 Q46,38 31,50 Z" fill="{hair}" stroke="{ink}" stroke-width="2.2" stroke-linejoin="round"/>'
        f'<path d="M39,35 Q49,30 59,35 Q66,38 71,35" fill="none" stroke="#64748B" stroke-width="1.5" stroke-linecap="round"/>'
        # Olhos, sobrancelhas, nariz, boca
        f'<path d="M40,46 Q45,43 50,46" fill="none" stroke="{ink}" stroke-width="2.1" stroke-linecap="round"/>'
        f'<path d="M58,46 Q63,43 68,46" fill="none" stroke="{ink}" stroke-width="2.1" stroke-linecap="round"/>'
        f'<circle cx="45" cy="53" r="3.4" fill="{eye_c}"/><circle cx="46.2" cy="51.8" r="1.1" fill="#FFF"/>'
        f'<circle cx="63" cy="53" r="3.4" fill="{eye_c}"/><circle cx="64.2" cy="51.8" r="1.1" fill="#FFF"/>'
        f'<path d="M54,54 L52,60 L56.5,60" fill="none" stroke="{ink}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        f"{mouth}"
        # Bloco de notas de imprensa + lápis erguido à direita
        f'<g transform="translate(76,58) rotate(6)">'
        f'<rect x="0" y="4" width="26" height="33" rx="3" fill="#FEF3C7" stroke="{ink}" stroke-width="2.2"/>'
        f'<line x1="4" y1="2" x2="4" y2="7" stroke="{ink}" stroke-width="2"/><line x1="10" y1="2" x2="10" y2="7" stroke="{ink}" stroke-width="2"/>'
        f'<line x1="16" y1="2" x2="16" y2="7" stroke="{ink}" stroke-width="2"/><line x1="22" y1="2" x2="22" y2="7" stroke="{ink}" stroke-width="2"/>'
        f'<line x1="5" y1="14" x2="21" y2="14" stroke="{ink}" stroke-width="1.6"/>'
        f'<line x1="5" y1="20" x2="19" y2="20" stroke="{ink}" stroke-width="1.6"/>'
        f'<line x1="5" y1="26" x2="16" y2="26" stroke="{ink}" stroke-width="1.6"/>'
        f'</g>'
        f'<g transform="translate(99,46) rotate(28)">'
        f'<rect x="0" y="0" width="6" height="24" rx="1.5" fill="#F59E0B" stroke="{ink}" stroke-width="1.8"/>'
        f'<polygon points="0,24 6,24 3,30" fill="{ink}"/>'
        f'</g>'
        f"</svg>"
    )


def client_avatar_js() -> str:
    """Devolve função JS `window.renderFullPersonSVG(state, coresMap)` para «Montar uma pessoa» (corpo inteiro)."""
    return r"""
window.renderFullPersonSVG = function(st, coresMap) {
  const ink = "#141A24";
  const hairMap = {escuro:"#202632", preto:"#1E242E", claro:"#EDD27A", louro:"#E8C55A", ruivo:"#C85228", castanho:"#6B4226"};
  const eyeMap = {castanhos:"#5C3A21", pretos:"#1D222B", azuis:"#1D6FA5", verdes:"#2F855A"};
  const getHex = (cid) => (coresMap && coresMap[cid] && coresMap[cid].hex) ? coresMap[cid].hex : "#1C7ED6";

  const isAlto = String(st.altura || "alta").indexOf("baix") === -1;
  const corp = String(st.constituicao || "magra");
  const sRx = corp.indexOf("fort") !== -1 ? 52 : (corp.indexOf("gord") !== -1 ? 55 : 41);
  const waistRx = corp.indexOf("fort") !== -1 ? 38 : (corp.indexOf("gord") !== -1 ? 49 : 31);
  const hRx = corp.indexOf("gord") !== -1 ? 33 : 29;
  const hRy = 34;

  const cx = 116;
  const headY = isAlto ? 64 : 84;
  const torsoTop = headY + 43;
  const waistY = isAlto ? 186 : 196;
  const footY = 292;

  const skin = "#EBC19D";
  const hFill = hairMap[st.cabelo_cor || "escuro"] || "#202632";
  const hHi = (st.cabelo_cor === "louro" || st.cabelo_cor === "claro") ? "#FFFBEB" : "#64748B";
  const eCol = eyeMap[st.olhos || "castanhos"] || "#5C3A21";

  const peca = st.peca_roupa || "camisola";
  const activeColor = getHex(st.cor_roupa || "preto");
  const neutralTop = "#E2E8F0";
  const neutralBottom = "#334155";
  const neutralShoe = "#475569";

  const topColor = (peca === "camisola" || peca === "casaco" || peca === "camisa") ? activeColor : neutralTop;
  const bottomColor = (peca === "saia" || peca === "calcas") ? activeColor : neutralBottom;
  const shoeColor = (peca === "tenis" || peca === "sapatos") ? activeColor : neutralShoe;

  const compr = st.cabelo_comprimento || "comprido";
  const forma = st.cabelo_forma || "ondulado";
  const pelos = st.pelos_faciais || "nenhum";
  const hasBarba = pelos === "barba" || pelos === "barba_e_bigode";
  const hasBigode = pelos === "bigode" || pelos === "barba_e_bigode";

  let p = [];
  p.push(`<rect x="4" y="4" width="212" height="312" rx="16" fill="#F8FAFC" stroke="#CBD5E1" stroke-width="2"/>`);
  // Régua de altura à esquerda
  p.push(`<line x1="22" y1="26" x2="22" y2="292" stroke="#94A3B8" stroke-width="1.6" stroke-dasharray="4 3"/>`);
  [[34, true, "ALTO/A"], [56, false, "BAIXO/A"]].forEach(([ry, matchAlto, lbl]) => {
    const on = (isAlto === matchAlto);
    p.push(`<line x1="14" y1="${ry}" x2="${on?31:26}" y2="${ry}" stroke="${on?ink:'#94A3B8'}" stroke-width="${on?2.8:1.4}"/>`);
  });
  p.push(`<ellipse cx="${cx}" cy="${footY+10}" rx="56" ry="8" fill="#E2E8F0"/>`);

  // Cabelo comprido / rabo-de-cavalo atrás
  if (compr === "comprido") {
    const bw = hRx + 9, bot = torsoTop + 26;
    if (forma === "liso") {
      p.push(`<path d="M${cx-bw},${headY-6} C${cx-bw-2},${headY-34} ${cx+bw+2},${headY-34} ${cx+bw},${headY-6} L${cx+bw+3},${bot} L${cx-bw-3},${bot} Z" fill="${hFill}" stroke="${ink}" stroke-width="2.1"/>`);
    } else if (forma === "ondulado") {
      p.push(`<path d="M${cx-bw},${headY-6} C${cx-bw},${headY-36} ${cx+bw},${headY-36} ${cx+bw},${headY-6} Q${cx+bw+8},${headY+12} ${cx+bw+2},${headY+28} Q${cx+bw+8},${headY+44} ${cx+bw+3},${bot} L${cx-bw-3},${bot} Q${cx-bw-8},${headY+44} ${cx-bw-2},${headY+28} Q${cx-bw-8},${headY+12} ${cx-bw},${headY-6} Z" fill="${hFill}" stroke="${ink}" stroke-width="2.1"/>`);
    } else {
      [-bw+2, bw-2].forEach(ox => [-6,10,26,42].forEach(oy => {
        p.push(`<circle cx="${cx+ox}" cy="${headY+oy}" r="11" fill="${hFill}" stroke="${ink}" stroke-width="1.9"/>`);
      }));
      p.push(`<rect x="${cx-bw+2}" y="${headY-12}" width="${(bw-2)*2}" height="62" fill="${hFill}"/>`);
    }
  } else if (compr === "rabo-de-cavalo") {
    const px = cx + hRx + 2, py = headY - 10;
    p.push(`<path d="M${px},${py} C${px+22},${py-6} ${px+28},${py+20} ${px+18},${py+44} C${px+10},${py+34} ${px+5},${py+16} ${px-2},${py+6} Z" fill="${hFill}" stroke="${ink}" stroke-width="2.1"/>`);
    p.push(`<rect x="${px-3}" y="${py-3}" width="6.5" height="10" rx="2.5" fill="#E64980" stroke="${ink}" stroke-width="1.7"/>`);
  }

  // Pernas / Calças ou Saia
  if (peca === "saia") {
    // Pernas visíveis abaixo da saia
    p.push(`<rect x="${cx-21}" y="${waistY+34}" width="14" height="${footY - waistY - 40}" rx="5" fill="${skin}" stroke="${ink}" stroke-width="2"/>`);
    p.push(`<rect x="${cx+7}" y="${waistY+34}" width="14" height="${footY - waistY - 40}" rx="5" fill="${skin}" stroke="${ink}" stroke-width="2"/>`);
    p.push(`<polygon points="${cx-waistRx},${waistY-2} ${cx+waistRx},${waistY-2} ${cx+waistRx+14},${waistY+44} ${cx-waistRx-14},${waistY+44}" fill="${bottomColor}" stroke="${ink}" stroke-width="2.4" stroke-linejoin="round"/>`);
    p.push(`<line x1="${cx-10}" y1="${waistY+8}" x2="${cx-15}" y2="${waistY+42}" stroke="${ink}" stroke-width="1.5" opacity="0.6"/>`);
    p.push(`<line x1="${cx+10}" y1="${waistY+8}" x2="${cx+15}" y2="${waistY+42}" stroke="${ink}" stroke-width="1.5" opacity="0.6"/>`);
  } else {
    // Calças compridas
    p.push(`<path d="M${cx-waistRx},${waistY-3} L${cx+waistRx},${waistY-3} L${cx+30},${footY-6} L${cx+7},${footY-6} L${cx},${waistY+26} L${cx-7},${footY-6} L${cx-30},${footY-6} Z" fill="${bottomColor}" stroke="${ink}" stroke-width="2.4" stroke-linejoin="round"/>`);
  }

  // Calçado: ténis (sola branca + atacadores) vs sapatos
  const isTenis = (peca === "tenis") || (peca !== "sapatos");
  [[-19, -1], [19, 1]].forEach(([ox, dir]) => {
    const sx = cx + ox;
    p.push(`<path d="M${sx-13},${footY-8} L${sx+13},${footY-8} Q${sx+17*dir+4},${footY-2} ${sx+16*dir},${footY+8} L${sx-14*dir},${footY+8} Z" fill="${shoeColor}" stroke="${ink}" stroke-width="2.2" stroke-linejoin="round"/>`);
    if (isTenis) {
      p.push(`<line x1="${sx-14}" y1="${footY+6}" x2="${sx+15}" y2="${footY+6}" stroke="#FFFFFF" stroke-width="2.8"/>`);
      p.push(`<line x1="${sx-4}" y1="${footY-4}" x2="${sx+4}" y2="${footY-4}" stroke="#FFFFFF" stroke-width="1.7"/>`);
      p.push(`<line x1="${sx-4}" y1="${footY-1}" x2="${sx+4}" y2="${footY-1}" stroke="#FFFFFF" stroke-width="1.7"/>`);
    }
  });

  // Tronco / Camisola, Camisa ou Casaco
  p.push(`<path d="M${cx-waistRx},${waistY} L${cx-sRx},${torsoTop+14} Q${cx-sRx+6},${torsoTop-4} ${cx-14},${torsoTop-5} L${cx+14},${torsoTop-5} Q${cx+sRx-6},${torsoTop-4} ${cx+sRx},${torsoTop+14} L${cx+waistRx},${waistY} Z" fill="${topColor}" stroke="${ink}" stroke-width="2.4" stroke-linejoin="round"/>`);
  if (peca === "casaco") {
    p.push(`<polygon points="${cx-12},${torsoTop-4} ${cx+12},${torsoTop-4} ${cx+9},${waistY} ${cx-9},${waistY}" fill="#FFFFFF" stroke="${ink}" stroke-width="1.8"/>`);
    p.push(`<polyline points="${cx-13},${torsoTop-4} ${cx-22},${torsoTop+20} ${cx-10},${torsoTop+28}" fill="none" stroke="${ink}" stroke-width="2"/>`);
    p.push(`<polyline points="${cx+13},${torsoTop-4} ${cx+22},${torsoTop+20} ${cx+10},${torsoTop+28}" fill="none" stroke="${ink}" stroke-width="2"/>`);
  } else if (peca === "camisa") {
    p.push(`<polygon points="${cx-13},${torsoTop-5} ${cx-2},${torsoTop+4} ${cx-11},${torsoTop+12}" fill="#FFF" stroke="${ink}" stroke-width="1.8"/>`);
    p.push(`<polygon points="${cx+13},${torsoTop-5} ${cx+2},${torsoTop+4} ${cx+11},${torsoTop+12}" fill="#FFF" stroke="${ink}" stroke-width="1.8"/>`);
    p.push(`<line x1="${cx}" y1="${torsoTop+4}" x2="${cx}" y2="${waistY}" stroke="${ink}" stroke-width="1.8"/>`);
    [torsoTop+18, torsoTop+34, torsoTop+50].forEach(by => { if (by < waistY - 6) p.push(`<circle cx="${cx+4}" cy="${by}" r="1.9" fill="${ink}"/>`); });
  } else {
    p.push(`<path d="M${cx-14},${torsoTop-4} Q${cx},${torsoTop+7} {cx+14},${torsoTop-4}" fill="none" stroke="${ink}" stroke-width="2.2"/>`.replace("{cx+14}", String(cx+14)));
  }

  // Pescoço, Orelhas, Cabeça
  p.push(`<rect x="${cx-9}" y="${headY+26}" width="18" height="16" rx="4" fill="${skin}" stroke="${ink}" stroke-width="2"/>`);
  p.push(`<ellipse cx="${cx-hRx-3}" cy="${headY+3}" rx="5.5" ry="9" fill="${skin}" stroke="${ink}" stroke-width="2"/><ellipse cx="${cx+hRx+3}" cy="${headY+3}" rx="5.5" ry="9" fill="${skin}" stroke="${ink}" stroke-width="2"/>`);
  p.push(`<ellipse cx="${cx}" cy="${headY}" rx="${hRx}" ry="${hRy}" fill="${skin}" stroke="${ink}" stroke-width="2.3"/>`);

  if (hasBarba) {
    const bFill = compr === "careca" ? "#202632" : hFill;
    const by = headY + 6;
    p.push(`<path d="M${cx-hRx+2},${by} Q${cx-hRx+1},${headY+hRy+4} ${cx},${headY+hRy+5} Q${cx+hRx-1},${headY+hRy+4} ${cx+hRx-2},${by} L${cx+hRx-8},${by+3} Q${cx+14},${headY+22} ${cx+11},${headY+15} L${cx-11},${headY+15} Q${cx-14},${headY+22} ${cx-hRx+8},${by+3} Z" fill="${bFill}" stroke="${ink}" stroke-width="1.9"/>`);
  }

  const ey = headY - 3, exO = 11.5;
  p.push(`<path d="M${cx-exO-6},${ey-8} Q${cx-exO},${ey-11} ${cx-exO+5},${ey-8}" fill="none" stroke="${ink}" stroke-width="2.1" stroke-linecap="round"/><path d="M${cx+exO-5},${ey-8} Q${cx+exO},${ey-11} ${cx+exO+6},${ey-8}" fill="none" stroke="${ink}" stroke-width="2.1" stroke-linecap="round"/>`);
  [-1,1].forEach(s => {
    const ex = cx + s*exO;
    p.push(`<ellipse cx="${ex}" cy="${ey}" rx="5.6" ry="4.3" fill="#FFF" stroke="${ink}" stroke-width="1.7"/><circle cx="${ex}" cy="${ey}" r="3" fill="${eCol}"/><circle cx="${ex}" cy="${ey}" r="1.4" fill="${ink}"/><circle cx="${ex+1}" cy="${ey-1}" r="0.8" fill="#FFF"/>`);
  });
  p.push(`<path d="M${cx},${ey+2.5} L${cx-2.6},${headY+8} Q${cx},${headY+10} ${cx+2.6},${headY+8}" fill="none" stroke="${ink}" stroke-width="1.7" stroke-linecap="round"/>`);
  const my = headY + 18;
  if (hasBarba) p.push(`<ellipse cx="${cx}" cy="${my}" rx="8" ry="3.6" fill="${skin}"/>`);
  p.push(`<path d="M${cx-7},${my-1} Q${cx},${my+4} ${cx+7},${my-1}" fill="none" stroke="${ink}" stroke-width="1.9" stroke-linecap="round"/>`);

  if (hasBigode) {
    const mFill = compr === "careca" ? "#202632" : hFill;
    const mmy = headY + 12.5;
    p.push(`<path d="M${cx},${mmy-1.8} C${cx-5},${mmy-4} ${cx-13},${mmy+0.8} ${cx-15},${mmy+4} C${cx-9},${mmy+5} ${cx-3},${mmy+2} ${cx},${mmy+1.5} C${cx+3},${mmy+2} ${cx+9},${mmy+5} ${cx+15},${mmy+4} C${cx+13},${mmy+0.8} ${cx+5},${mmy-4} ${cx},${mmy-1.8} Z" fill="${mFill}" stroke="${ink}" stroke-width="1.5"/>`);
  }

  if (st.oculos) {
    p.push(`<rect x="${cx-exO-9}" y="${ey-7.5}" width="17.5" height="14" rx="4" fill="rgba(219,234,254,0.3)" stroke="${ink}" stroke-width="2.3"/><rect x="${cx+exO-8.5}" y="${ey-7.5}" width="17.5" height="14" rx="4" fill="rgba(219,234,254,0.3)" stroke="${ink}" stroke-width="2.3"/><line x1="${cx-exO+8.5}" y1="${ey-1.5}" x2="${cx+exO-8.5}" y2="${ey-1.5}" stroke="${ink}" stroke-width="2.2"/><line x1="${cx-hRx-1}" y1="${ey-1.5}" x2="${cx-exO-9}" y2="${ey-1.5}" stroke="${ink}" stroke-width="2"/><line x1="${cx+exO+9}" y1="${ey-1.5}" x2="${cx+hRx+1}" y2="${ey-1.5}" stroke="${ink}" stroke-width="2"/>`);
  }

  const top = headY - hRy;
  if (compr === "careca") {
    p.push(`<path d="M${cx-12},${top+8} Q${cx-3},${top+3} ${cx+7},${top+6}" fill="none" stroke="#FFF" stroke-width="2" stroke-linecap="round"/>`);
  } else if (forma === "encaracolado") {
    [[cx-23,top+13,9],[cx-14,top+5,10],[cx-2,top+2,11],[cx+9,top+4,10],[cx+20,top+10,9],[cx+25,top+18,7.5],[cx-26,top+19,7.5]].forEach(([x,y,r])=>{
      p.push(`<circle cx="${x}" cy="${y}" r="${r}" fill="${hFill}" stroke="${ink}" stroke-width="1.9"/>`);
    });
  } else if (forma === "ondulado") {
    p.push(`<path d="M${cx-hRx-2},${headY-6} C${cx-hRx-3},${top-8} ${cx+hRx+3},${top-8} ${cx+hRx+2},${headY-6} Q${cx+18},${top+16} ${cx+8},${top+11} Q${cx-2},${top+18} ${cx-12},${top+11} Q${cx-20},${top+17} ${cx-hRx-2},${headY-6} Z" fill="${hFill}" stroke="${ink}" stroke-width="2.1"/>`);
  } else if (compr === "rabo-de-cavalo") {
    p.push(`<path d="M${cx-hRx-1},${headY-6} C${cx-hRx-2},${top-7} ${cx+hRx+2},${top-7} ${cx+hRx+1},${headY-6} Q${cx+13},${top+11} ${cx},${top+9} Q${cx-13},${top+11} ${cx-hRx-1},${headY-6} Z" fill="${hFill}" stroke="${ink}" stroke-width="2.1"/>`);
  } else {
    p.push(`<path d="M${cx-hRx-2},${headY-5} C${cx-hRx-3},${top-8} ${cx+hRx+3},${top-8} ${cx+hRx+2},${headY-5} L${cx+13},${top+12} L${cx+8},${top+7} L${cx-18},${top+13} Z" fill="${hFill}" stroke="${ink}" stroke-width="2.1"/><line x1="${cx-12}" y1="${top+5}" x2="${cx+7}" y2="${top+4}" stroke="${hHi}" stroke-width="1.4"/>`);
  }

  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 320" class="builder-svg" role="img" aria-label="Figura interativa">${p.join("")}</svg>`;
};
""".strip()


render_suspect_svg = render_avatar_svg
gerar_avatar_svg = render_avatar_svg
avatar_svg = render_avatar_svg
draw_person_svg = render_avatar_svg
guide_svg = render_guide_svg


def blank_face_svg(*, size: Optional[int] = None, bw: bool = True) -> str:
    """Moldura de rosto vazio para o exercício de desenhar a cara."""
    return render_avatar_svg({}, bw=bw, size=size, blank_face=True, show_height_ruler=False)
