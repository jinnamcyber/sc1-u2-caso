"""Motor de áudio offline PT-PT (voz Joana do macOS + cache AAC .m4a + fallback Web Speech).

Gera clipes compactos em AAC (.m4a) codificados como data URI `data:audio/mp4;base64,...`
e guarda-os em `src/motor/_audio_cache.json` para que reconstruções repetidas sejam
instantâneas e funcionem 100% offline.
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, Iterable, Mapping, Optional, Union

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE_PATH = os.path.join(HERE, "_audio_cache.json")
SAY_BIN = "/usr/bin/say"
AFCONVERT_BIN = "/usr/bin/afconvert"
AFINFO_BIN = "/usr/bin/afinfo"


def normalize_phrase(text: str) -> str:
    """Limpa espaços e aspas angulares supérfluas para leitura natural."""
    s = (text or "").replace("«", "").replace("»", "").replace("↔", ", ")
    return re.sub(r"\s+", " ", s).strip()


def audio_key(text: str) -> str:
    """Chave determinística curta para indexar frases de áudio."""
    norm = normalize_phrase(text)
    return "a_" + hashlib.sha1(norm.encode("utf-8")).hexdigest()[:10]


def load_cache(cache_path: Union[str, Path] = CACHE_PATH) -> Dict[str, str]:
    p = str(cache_path)
    if not os.path.exists(p):
        return {}
    try:
        with open(p, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        if isinstance(data, dict):
            return {
                str(k): str(v)
                for k, v in data.items()
                if isinstance(v, str) and v.startswith("data:audio/") and len(v) > 900
            }
    except Exception:
        pass
    return {}


def save_cache(cache: Dict[str, str], cache_path: Union[str, Path] = CACHE_PATH) -> None:
    p = str(cache_path)
    tmp = p + ".tmp"
    with open(tmp, "w", encoding="utf-8") as fh:
        json.dump(dict(sorted(cache.items())), fh, ensure_ascii=False, indent=1)
    os.replace(tmp, p)


def _aiff_has_real_audio(aiff_path: str) -> bool:
    """Confirma que o ficheiro AIFF tem amostras reais (>0 bytes de som)."""
    if not os.path.exists(aiff_path) or os.path.getsize(aiff_path) <= 4200:
        return False
    if os.path.exists(AFINFO_BIN):
        proc = subprocess.run([AFINFO_BIN, aiff_path], capture_output=True, text=True)
        m = re.search(r"audio bytes:\s*(\d+)", proc.stdout)
        if m and int(m.group(1)) == 0:
            return False
    return True


def synthesize_phrase(
    text: str,
    *,
    voice: str = "Joana",
    rate: int = 172,
    cache: Optional[Dict[str, str]] = None,
    cache_path: Union[str, Path] = CACHE_PATH,
    persist_cache: bool = True,
) -> Optional[str]:
    """Sintetiza uma frase em PT-PT com `say -v Joana` e devolve `data:audio/mp4;base64,...`."""
    phrase = normalize_phrase(text)
    if not phrase:
        return None

    own_cache = cache is None
    bank = load_cache(cache_path) if own_cache else cache  # type: ignore[assignment]
    if phrase in bank and len(bank[phrase]) > 900:
        return bank[phrase]

    if not (os.path.exists(SAY_BIN) and os.path.exists(AFCONVERT_BIN)):
        return None

    tmpdir = tempfile.mkdtemp(prefix="caso_tts_")
    try:
        aiff_path = os.path.join(tmpdir, "clip.aiff")
        m4a_path = os.path.join(tmpdir, "clip.m4a")
        r1 = subprocess.run(
            [SAY_BIN, "-v", voice, "-r", str(rate), "-o", aiff_path, "--", phrase],
            capture_output=True,
            text=True,
        )
        if r1.returncode != 0 or not _aiff_has_real_audio(aiff_path):
            return None

        r2 = subprocess.run(
            [AFCONVERT_BIN, "-f", "m4af", "-d", "aac", "-b", "32000", aiff_path, m4a_path],
            capture_output=True,
            text=True,
        )
        if r2.returncode != 0 or not os.path.exists(m4a_path) or os.path.getsize(m4a_path) < 700:
            return None

        with open(m4a_path, "rb") as fh:
            b64 = base64.b64encode(fh.read()).decode("ascii")
        uri = f"data:audio/mp4;base64,{b64}"
        bank[phrase] = uri
        if own_cache and persist_cache:
            save_cache(bank, cache_path)
        return uri
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def build_audio_map(
    items: Iterable[Any],
    cache_path: Union[str, Path] = CACHE_PATH,
    *,
    voice: str = "Joana",
    rate: int = 172,
) -> Dict[str, str]:
    """Aceita lista de dicts `{"id": ..., "texto_pt": ...}` ou strings e devolve `{chave: data_uri}`."""
    cache = load_cache(cache_path)
    dirty = False
    out: Dict[str, str] = {}

    for item in items:
        item_id = ""
        raw_txt = ""
        if isinstance(item, Mapping):
            item_id = str(item.get("id") or "")
            raw_txt = str(item.get("texto_pt") or item.get("text") or "")
        elif isinstance(item, str):
            raw_txt = item

        norm = normalize_phrase(raw_txt)
        if not norm:
            continue
        before = norm in cache
        uri = synthesize_phrase(norm, voice=voice, rate=rate, cache=cache, cache_path=cache_path, persist_cache=False)
        if uri:
            if not before:
                dirty = True
            k = item_id or audio_key(norm)
            out[k] = uri
            out[audio_key(norm)] = uri

    if dirty:
        save_cache(cache, cache_path)
    return out


gerar_mapa_audio = build_audio_map
generate_audio_clips = build_audio_map


def client_audio_js() -> str:
    """JS offline para reproduzir tags `<audio>` Joana embutidas + reserva Web Speech pt-PT."""
    return r"""
(function(){
  let currentAudio = null;
  window.playPT = function(textOrEl, explicitKey) {
    let key = explicitKey || "", phrase = "", btn = null;
    if (textOrEl && typeof textOrEl === "object" && textOrEl.dataset) {
      btn = textOrEl;
      key = btn.dataset.audioId || btn.dataset.audioKey || key;
      phrase = btn.dataset.speak || "";
    } else {
      phrase = String(textOrEl || "").trim();
    }
    if (currentAudio) {
      try { currentAudio.pause(); currentAudio.currentTime = 0; } catch(e) {}
      currentAudio = null;
    }
    document.querySelectorAll(".is-speaking").forEach(el => el.classList.remove("is-speaking"));
    if (btn) btn.classList.add("is-speaking");
    const done = () => { if (btn) btn.classList.remove("is-speaking"); };

    const norm = phrase.replace(/[«»]/g, "").replace(/↔/g, ", ").replace(/\s+/g, " ").trim();
    const byText = window.CASO_AUDIO_TEXT_MAP || {};
    const resolvedId = key || byText[norm] || "";
    const tag = resolvedId ? document.getElementById("aud-el-" + resolvedId) : null;

    if (tag && tag.getAttribute("src")) {
      currentAudio = tag;
      tag.onended = done;
      tag.onerror = () => fallbackSpeech(norm, done);
      try {
        tag.currentTime = 0;
        const p = tag.play();
        if (p && p.catch) p.catch(() => fallbackSpeech(norm, done));
        return;
      } catch(e) {}
    }
    fallbackSpeech(norm, done);
  };

  function fallbackSpeech(text, done) {
    if (!text || !("speechSynthesis" in window)) { done(); return; }
    try {
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = "pt-PT";
      u.rate = 0.9;
      const voices = window.speechSynthesis.getVoices ? window.speechSynthesis.getVoices() : [];
      const v = voices.find(x => /Joana/i.test(x.name))
        || voices.find(x => /^pt[-_]PT/i.test(x.lang))
        || voices.find(x => /^pt/i.test(x.lang));
      if (v) u.voice = v;
      u.onend = done;
      u.onerror = done;
      window.speechSynthesis.speak(u);
    } catch(e) { done(); }
  }
})();
""".strip()


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and os.path.exists(sys.argv[1]):
        with open(sys.argv[1], "r", encoding="utf-8") as f_in:
            phrases_in = json.load(f_in)
        res_map = build_audio_map(phrases_in, CACHE_PATH)
        print(f"Áudio em cache atualizado: {len(load_cache(CACHE_PATH))} frases ({len(res_map)} entradas mapeadas).")

