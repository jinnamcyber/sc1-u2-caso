#!/usr/bin/env python3
"""Construtor único do projeto SC1 APOIO Unidade 2 — O caso da mochila.

Uso:
  python3 build.py
    1) Gera `output/caso-u2.html` (ecrã interativo offline do professor)
    2) Gera `output/ficha-aluno.pdf` e `output/ficha-solucoes.pdf` (A4 P&B >= 12pt)
    3) Executa `check.py` (falha se qualquer regra não passar)
"""
from __future__ import annotations

import argparse
import inspect
import sys
from pathlib import Path
from typing import Any, Dict

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


def _collect_caso_bundle() -> Dict[str, Any]:
    from src import (
        CASO_META,
        CONSULTA_U2,
        CONSTRUTOR_PESSOA,
        CORES_U2,
        GUIA_PERSONAGEM,
        LICAO_1,
        LICOES,
        PISTAS,
        SUSPEITOS,
    )

    return {
        "caso_meta": CASO_META,
        "guia": GUIA_PERSONAGEM,
        "cores": CORES_U2,
        "pistas": PISTAS,
        "suspeitos": SUSPEITOS,
        "construtor_pessoa": CONSTRUTOR_PESSOA,
        "consulta": CONSULTA_U2,
        "licao_1": LICAO_1,
        "licoes": LICOES,
    }


def _build_screen(bundle: Dict[str, Any], output_dir: Path) -> Path:
    from src.motor import screen  # type: ignore

    out_html = output_dir / "caso-u2.html"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Preparar mapa de áudio opcional se src.motor.audio existir
    audio_map: Dict[str, str] = {}
    try:
        from src.motor import audio  # type: ignore

        frases = []
        for lic in bundle["licoes"]:
            frases.extend(lic.get("frases_audio", []))
        for fn_name in (
            "build_audio_map",
            "gerar_mapa_audio",
            "generate_audio_clips",
            "get_audio_data_uris",
            "build_audio_assets",
        ):
            fn_aud = getattr(audio, fn_name, None)
            if callable(fn_aud):
                sig = inspect.signature(fn_aud)
                if len(sig.parameters) == 0:
                    res = fn_aud()
                elif len(sig.parameters) == 1:
                    res = fn_aud(frases)
                else:
                    res = fn_aud(frases, ROOT / "src" / "motor" / "_audio_cache.json")
                if isinstance(res, dict):
                    audio_map = res
                break
    except Exception:
        pass

    # Invocar o gerador de ecrã agnóstico em src.motor.screen
    for fn_name in (
        "build_screen_html",
        "render_screen_html",
        "gerar_ecra_html",
        "render_html",
        "build_html",
        "render_caso_html",
    ):
        fn = getattr(screen, fn_name, None)
        if not callable(fn):
            continue
        sig = inspect.signature(fn)
        params = list(sig.parameters.keys())
        kwargs: Dict[str, Any] = {}
        mapping = {
            "caso_data": bundle,
            "bundle": bundle,
            "dados": bundle,
            "caso_meta": bundle["caso_meta"],
            "guia": bundle["guia"],
            "guia_personagem": bundle["guia"],
            "cores": bundle["cores"],
            "cores_u2": bundle["cores"],
            "pistas": bundle["pistas"],
            "suspeitos": bundle["suspeitos"],
            "construtor": bundle["construtor_pessoa"],
            "construtor_pessoa": bundle["construtor_pessoa"],
            "licao": bundle["licao_1"],
            "licao_1": bundle["licao_1"],
            "licoes": bundle["licoes"],
            "audio_map": audio_map,
            "audios": audio_map,
            "mapa_audio": audio_map,
            "output_path": out_html,
            "out_path": out_html,
        }
        for p_name in params:
            if p_name in mapping:
                kwargs[p_name] = mapping[p_name]
        result = fn(**kwargs) if kwargs else fn(bundle)
        if isinstance(result, Path):
            return result
        if isinstance(result, str) and "<html" in result.lower():
            out_html.write_text(result, encoding="utf-8")
            return out_html
        if out_html.exists():
            return out_html

    raise RuntimeError("Não foi encontrada função compatível em src.motor.screen para gerar output/caso-u2.html.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Constrói HTML interativo + PDFs A4 e corre check.py.")
    parser.add_argument(
        "--paper-only",
        action="store_true",
        help="Constrói e valida apenas os PDFs A4 (ficha-aluno.pdf e ficha-solucoes.pdf).",
    )
    args = parser.parse_args()

    output_dir = ROOT / "output"
    bundle = _collect_caso_bundle()

    from src.motor.paper import build_paper_pdfs
    import shutil

    for lic in bundle["licoes"]:
        num = lic.get("numero", 1)
        a_pdf, s_pdf = build_paper_pdfs(bundle, lic, output_dir, prefix=f"ficha-licao{num}")
        print(f"[BUILD] Gerado: {a_pdf}")
        print(f"[BUILD] Gerado: {s_pdf}")
        if num == 1:
            shutil.copy2(a_pdf, output_dir / "ficha-aluno.pdf")
            shutil.copy2(s_pdf, output_dir / "ficha-solucoes.pdf")

    if not args.paper_only:
        screen_html = _build_screen(bundle, output_dir)
        shutil.copy2(screen_html, ROOT / "index.html")
        print(f"[BUILD] Gerado: {screen_html} (+ index.html)")

    import check

    print("[CHECK] A executar validações automáticas...")
    if not check.run_all_checks(skip_screen=args.paper_only):
        sys.exit(1)
    print("[BUILD] Concluído com sucesso!")


if __name__ == "__main__":
    main()
