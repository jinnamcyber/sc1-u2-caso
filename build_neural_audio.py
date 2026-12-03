#!/usr/bin/env python3
"""Gera vozes neurais PT-PT naturais (Microsoft edge-tts: RaquelNeural + DuarteNeural)
para todas as frases das Lições 1-6, Consulta e cartões de suspeitos, guardando em
`src/motor/_audio_cache.json` para reprodução 100% offline no HTML.
"""
from __future__ import annotations

import asyncio
import base64
import json
import sys
import tempfile
from pathlib import Path

import edge_tts

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from build import _collect_caso_bundle
from src.motor import audio
from src.motor.screen import _collect_speakable_texts

VOICES = {
    "F": "pt-PT-RaquelNeural",
    "M": "pt-PT-DuarteNeural",
}
RATE = "-8%"
CACHE_PATH = ROOT / "src" / "motor" / "_audio_cache.json"


async def synthesize_all() -> None:
    bundle = _collect_caso_bundle()
    items = _collect_speakable_texts(
        bundle["guia"],
        bundle["pistas"],
        bundle["suspeitos"],
        bundle["licoes"],
        consulta=bundle.get("consulta"),
    )
    print(f"[NEURAL TTS] Total de frases a sintetizar: {len(items)}", flush=True)

    sem = asyncio.Semaphore(6)
    new_cache: dict[str, str] = {}
    done = 0

    with tempfile.TemporaryDirectory(prefix="caso-neural-") as tmp_dir:
        tmp = Path(tmp_dir)

        async def one(idx: int, item: dict[str, str]) -> None:
            nonlocal done
            text = item["texto_pt"]
            voice = VOICES.get(item.get("gender", "F"), VOICES["F"])
            mp3_path = tmp / f"clip_{idx}.mp3"
            async with sem:
                for attempt in range(3):
                    try:
                        await asyncio.wait_for(
                            edge_tts.Communicate(text, voice=voice, rate=RATE).save(str(mp3_path)),
                            timeout=30,
                        )
                        raw = mp3_path.read_bytes()
                        if len(raw) < 800:
                            raise RuntimeError(f"Clipe vazio: {text}")
                        b64 = base64.b64encode(raw).decode("ascii")
                        new_cache[audio.normalize_phrase(text)] = f"data:audio/mpeg;base64,{b64}"
                        break
                    except Exception as exc:
                        if attempt == 2:
                            print(f"[AVISO] Falhou ({text[:40]}): {exc}", flush=True)
                        else:
                            await asyncio.sleep(attempt + 1)
            done += 1
            if done % 25 == 0 or done == len(items):
                print(f"[NEURAL TTS] {done}/{len(items)} frases prontas", flush=True)

        await asyncio.gather(*(one(i, it) for i, it in enumerate(items)))

    CACHE_PATH.write_text(json.dumps(new_cache, ensure_ascii=False), encoding="utf-8")
    size_mb = CACHE_PATH.stat().st_size / (1024 * 1024)
    print(f"[NEURAL TTS] Gravado {len(new_cache)} clipes neurais em {CACHE_PATH} ({size_mb:.2f} MB)", flush=True)


if __name__ == "__main__":
    asyncio.run(synthesize_all())
