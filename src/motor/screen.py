"""Montador HTML standalone e 100% agnóstico para o ecrã do professor.

Combina dados arbitrários do caso e da lição com retratos SVG vetoriais,
clipes de voz offline em cache, CSS de projeção e motor interativo JS,
sem depender de qualquer conteúdo fixo de unidade.
"""
from __future__ import annotations

import copy
import html
import json
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Union

from . import audio, avatars
from .screen_css import get_screen_css
from .screen_js import get_screen_js


def _esc(val: Any) -> str:
    return html.escape(str(val or ""), quote=True)


def _safe_json(data: Any) -> str:
    raw = json.dumps(data, ensure_ascii=False)
    return raw.replace(' xmlns=\\"http://www.w3.org/2000/svg\\"', "").replace("</", "<\\/")


def _collect_speakable_texts(
    guia: Mapping[str, Any],
    pistas: List[Dict[str, Any]],
    suspeitos: List[Dict[str, Any]],
    licao: Mapping[str, Any],
) -> List[Dict[str, str]]:
    """Recolhe frases faláveis da lição ativa para mapear áudio offline."""
    items: List[Dict[str, str]] = []
    seen: set[str] = set()

    def add(txt: Any, explicit_id: str = "") -> None:
        norm = audio.normalize_phrase(str(txt or ""))
        if not norm or norm in seen:
            return
        seen.add(norm)
        items.append({"id": explicit_id or audio.audio_key(norm), "texto_pt": norm})

    for fr in licao.get("frases_audio", []) or []:
        if isinstance(fr, Mapping):
            add(fr.get("texto_pt"), str(fr.get("id") or ""))
        elif isinstance(fr, str):
            add(fr)

    add(guia.get("saudacao_pt"))
    p_max = int(licao.get("pista_numero") or 1)
    for p in pistas:
        if int(p.get("numero") or 0) <= p_max:
            add(p.get("texto_pt"))

    for sl in licao.get("slides_ensinar", []) or []:
        add(sl.get("fala_guia_pt"))
        add(sl.get("destaque_pt"))
        tab = sl.get("tabela_conjugacao")
        if isinstance(tab, Mapping):
            for lin in tab.get("linhas", []) or []:
                add(lin.get("exemplo_pt"))
        for c in sl.get("cartoes_revelar", []) or []:
            add(c.get("verso_pt"))

    gancho = licao.get("gancho_proxima_licao")
    if isinstance(gancho, Mapping):
        add(gancho.get("texto_pt"))

    for s in suspeitos:
        linhas = s.get("linhas_cartao") or {}
        if isinstance(linhas, Mapping):
            for k in range(1, p_max + 1):
                add(linhas.get(k) or linhas.get(str(k)))

    for ex in licao.get("exercicios_ficha", []) or []:
        if ex.get("descricao_cartao_pt"):
            add(ex.get("descricao_cartao_pt"))

    for rd in licao.get("rondas_equipas", []) or []:
        add(rd.get("pergunta_pt"))

    return items


def build_screen_html(
    bundle: Mapping[str, Any],
    licao: Optional[Mapping[str, Any]] = None,
    audio_map: Optional[Mapping[str, str]] = None,
    output_path: Optional[Union[str, Path]] = None,
) -> str:
    """Constrói o ficheiro HTML interativo completo e devolve o código HTML."""
    meta = copy.deepcopy(dict(bundle.get("caso_meta") or {}))
    cores = copy.deepcopy(dict(bundle.get("cores") or {}))
    guia_raw = copy.deepcopy(dict(bundle.get("guia") or {}))
    pistas = copy.deepcopy(list(bundle.get("pistas") or []))
    suspeitos_raw = copy.deepcopy(list(bundle.get("suspeitos") or []))
    construtor = copy.deepcopy(dict(bundle.get("construtor_pessoa") or bundle.get("construtor") or {}))
    lic_raw = licao or bundle.get("licao_1") or (bundle.get("licoes") or [{}])[0]
    lic = copy.deepcopy(dict(lic_raw or {}))

    guia_raw["svg"] = avatars.render_guide_svg(guia_raw, size=72, bw=False, cores=cores)

    suspeitos_enriched: List[Dict[str, Any]] = []
    for idx, s in enumerate(suspeitos_raw, start=1):
        sc = dict(s)
        sc["svg_cor"] = avatars.render_avatar_svg(sc, bw=False, cores=cores, uid=f"sus{sc.get('numero', idx)}")
        suspeitos_enriched.append(sc)

    for ex in lic.get("exercicios_ficha", []) or []:
        if isinstance(ex, dict) and ex.get("tipo") == "desenhar_rosto":
            ex["svg_vazio"] = avatars.blank_face_svg(bw=False)
            ex["svg_alvo"] = avatars.render_avatar_svg(
                ex.get("retrato_alvo") or {},
                bw=False,
                cores=cores,
                show_height_ruler=False,
                uid=f"alvo{ex.get('numero', 4)}",
            )

    # Preparar banco de áudio offline a partir de audio_map + cache persistente
    speak_items = _collect_speakable_texts(guia_raw, pistas, suspeitos_enriched, lic)
    cached_bank = audio.load_cache()
    provided_map = dict(audio_map or {})
    text_to_id: Dict[str, str] = {}
    id_to_uri: Dict[str, str] = {}

    for item in speak_items:
        norm = audio.normalize_phrase(item["texto_pt"])
        key_hash = audio.audio_key(norm)
        aid = item["id"] or key_hash
        uri = provided_map.get(aid) or provided_map.get(key_hash) or cached_bank.get(norm)
        if uri and uri.startswith("data:audio/"):
            id_to_uri[aid] = uri
            text_to_id[norm] = aid

    audio_tags = "".join(
        f'<audio id="aud-el-{_esc(aid)}" preload="auto" src="{_esc(uri)}"></audio>'
        for aid, uri in id_to_uri.items()
    )

    etapas = lic.get("etapas") or [
        {"ordem": 1, "chave": "pista", "nome_pt": "1. A Pista", "nome_zh": ""},
        {"ordem": 2, "chave": "ensinar", "nome_pt": "2. Ensinar", "nome_zh": ""},
        {"ordem": 3, "chave": "ficha", "nome_pt": "3. Ficha", "nome_zh": ""},
        {"ordem": 4, "chave": "caso", "nome_pt": "4. O Caso", "nome_zh": ""},
        {"ordem": 5, "chave": "gancho", "nome_pt": "5. Próxima Pista", "nome_zh": ""},
    ]
    ribbon_parts: List[str] = []
    for i, et in enumerate(etapas):
        if i > 0:
            ribbon_parts.append('<span class="step-arrow">→</span>')
        ribbon_parts.append(
            f'<button type="button" class="step-pill" data-step="{_esc(et.get("chave"))}" '
            f'onclick="CASO_UI.goStep(\'{_esc(et.get("chave"))}\')">'
            f'{_esc(et.get("nome_pt"))}<span class="zh">{_esc(et.get("nome_zh"))}</span></button>'
        )

    app_payload = {
        "caso_meta": meta,
        "guia": guia_raw,
        "cores": cores,
        "pistas": pistas,
        "suspeitos": suspeitos_enriched,
        "construtor": construtor,
        "licao": lic,
    }

    titulo_doc = f"{meta.get('titulo', 'Caso')} — {lic.get('titulo_pt', '')}".strip(" —")
    html_out = f"""<!DOCTYPE html>
<html lang="pt-PT">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{_esc(titulo_doc)}</title>
<style>
{get_screen_css()}
</style>
</head>
<body>
<header class="topbar">
  <div>
    <div class="brand-title">{_esc(meta.get("titulo"))} <span class="zh">{_esc(meta.get("titulo_zh"))}</span></div>
    <div class="brand-sub">{_esc(lic.get("titulo_pt"))} · {_esc(meta.get("disciplina"))} <span class="zh">{_esc(lic.get("titulo_zh"))}</span></div>
  </div>
  <nav class="mode-tabs" aria-label="Modos da aula">
    <button type="button" class="mode-tab active" data-mode="ensinar" onclick="CASO_UI.setMode('ensinar')">Ensinar</button>
    <button type="button" class="mode-tab" data-mode="montar" onclick="CASO_UI.setMode('montar')">Montar uma pessoa</button>
    <button type="button" class="mode-tab" data-mode="caso" onclick="CASO_UI.setMode('caso')">O caso</button>
    <button type="button" class="mode-tab" data-mode="ficha" onclick="CASO_UI.setMode('ficha')">Ficha</button>
    <button type="button" class="mode-tab" data-mode="equipas" onclick="CASO_UI.setMode('equipas')">Equipas</button>
  </nav>
  <div class="top-actions">
    <button type="button" id="btn-zh" class="zh-toggle" onclick="CASO_UI.toggleZh()">繁體中文: OFF</button>
  </div>
</header>
<div class="step-ribbon" role="navigation" aria-label="Etapas da lição">
  {"".join(ribbon_parts)}
</div>
<main id="stage-root" class="stage">
  <noscript>Ative o JavaScript no navegador para utilizar o ecrã interativo.</noscript>
</main>
<div id="audio-bank" hidden>{audio_tags}</div>
<script>window.CASO_APP = {_safe_json(app_payload)};</script>
<script>window.CASO_AUDIO_TEXT_MAP = {_safe_json(text_to_id)};</script>
<script>{avatars.client_avatar_js()}</script>
<script>{audio.client_audio_js()}</script>
<script>{get_screen_js()}</script>
</body>
</html>
"""
    if output_path is not None:
        out_p = Path(output_path)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(html_out, encoding="utf-8")
    return html_out


render_screen_html = build_screen_html
gerar_ecra_html = build_screen_html
render_html = build_screen_html
build_html = build_screen_html
render_caso_html = build_screen_html
