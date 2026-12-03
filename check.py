#!/usr/bin/env python3
"""Validador automático do projeto SC1 APOIO Unidade 2 — O caso da mochila.

Termina com código != 0 se QUALQUER regra falhar:
1. Lógica matemática do caso (12 suspeitos, 5 pistas, trajetória 12->8->5->4->2->1,
   nenhuma pista isolada resolve, todas as 5 pistas necessárias, culpado sem viés de posição/nome).
2. Motor 100% agnóstico em `src/motor/` (sem importações nem nomes fixos do caso U2).
3. Chaves de resposta sem padrões visíveis (sem alternância, sem ciclos, sem viés na 1.ª opção,
   tarefas de associação/banco com +1 opção extra).
4. Zero fugas de respostas/notas/chinês em `output/ficha-aluno.pdf` e paridade de páginas com `ficha-solucoes.pdf`.
5. Auditoria DOM em Google Chrome headless das folhas A4 (zero transbordo e font-size >= 12pt / 16px).
6. Auditoria offline de `output/caso-u2.html` (zero URLs externos de rede e arranque limpo em 1280x800 e 1920x1080).
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Sequence

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
ALLOWED_XML_NAMESPACES = {
    "http://www.w3.org/2000/svg",
    "http://www.w3.org/1999/xlink",
    "http://www.w3.org/1999/xhtml",
}


class CheckFailure(Exception):
    """Erro de validação de uma regra obrigatória."""


def _fail(msg: str) -> None:
    raise CheckFailure(msg)


# ---------------------------------------------------------------------------
# 1. Lógica do caso (12 suspeitos, 5 pistas)
# ---------------------------------------------------------------------------
def check_case_logic() -> str:
    from src.caso import (
        CASO_META,
        PISTAS,
        SUSPEITOS,
        avaliar_pista_nos_tracos,
        filtrar_suspeitos,
        resolver_ate_licao,
    )

    if len(SUSPEITOS) != 12:
        _fail(f"Esperados 12 suspeitos, encontrados {len(SUSPEITOS)}.")
    if len(PISTAS) != 5:
        _fail(f"Esperadas 5 pistas, encontradas {len(PISTAS)}.")

    numeros = [int(s["numero"]) for s in SUSPEITOS]
    if numeros != list(range(1, 13)):
        _fail(f"Numeração dos suspeitos inválida: {numeros}.")

    ids = [str(s["id"]) for s in SUSPEITOS]
    nomes = [str(s["nome"]) for s in SUSPEITOS]
    if len(set(ids)) != 12 or len(set(nomes)) != 12:
        _fail("IDs ou nomes de suspeitos duplicados.")

    for s in SUSPEITOS:
        linhas_pt = s.get("linhas_cartao", {})
        linhas_zh = s.get("linhas_cartao_zh", {})
        for k in range(1, 6):
            if not str(linhas_pt.get(k, "")).strip():
                _fail(f"Suspeito {s['id']} sem linhas_cartao[{k}].")
            if not str(linhas_zh.get(k, "")).strip():
                _fail(f"Suspeito {s['id']} sem linhas_cartao_zh[{k}].")

        cumpre_decl = s.get("cumpre_pistas", {})
        first_false = None
        for k in range(1, 6):
            calc = avaliar_pista_nos_tracos(k, s)
            if bool(cumpre_decl.get(k)) != calc:
                _fail(
                    f"Suspeito {s['id']} tem cumpre_pistas[{k}]={cumpre_decl.get(k)} "
                    f"mas avaliar_pista_nos_tracos devolveu {calc}."
                )
            if not calc and first_false is None:
                first_false = k
        if s.get("eliminado_na_pista") != first_false:
            _fail(
                f"Suspeito {s['id']} tem eliminado_na_pista={s.get('eliminado_na_pista')}, "
                f"esperado {first_false}."
            )

    traj = [len(resolver_ate_licao(k)) for k in range(0, 6)]
    esperada = list(CASO_META.get("trajetoria_esperada", [12, 8, 5, 4, 2, 1]))
    if traj != esperada:
        _fail(f"Trajetória real {traj} difere da esperada {esperada}.")

    for idx in range(1, len(traj)):
        if traj[idx] >= traj[idx - 1]:
            _fail(f"A pista {idx} não reduziu os suspeitos: {traj}.")

    finais = resolver_ate_licao(5)
    if len(finais) != 1:
        _fail(f"No fim das 5 pistas deve restar exatamente 1 pessoa, restaram {len(finais)}.")
    culpado = finais[0]

    if (
        culpado["id"] != CASO_META["culpado_id"]
        or culpado["numero"] != CASO_META["culpado_numero"]
        or culpado["nome"] != CASO_META["culpado_nome"]
    ):
        _fail("Dados do culpado final não coincidem com CASO_META.")

    if int(culpado["numero"]) in (1, len(SUSPEITOS)):
        _fail(f"O culpado não pode ser o primeiro nem o último suspeito (#{culpado['numero']}).")

    nomes_alfa = sorted(nomes, key=lambda n: n.lower())
    if str(culpado["nome"]) in (nomes_alfa[0], nomes_alfa[-1]):
        _fail(f"O nome do culpado ({culpado['nome']}) não pode ser o 1.º nem o último alfabeticamente.")

    # Verificar eliminados por pista
    prev_ids = {str(s["id"]) for s in SUSPEITOS}
    for k in range(1, 6):
        curr_ids = {str(s["id"]) for s in resolver_ate_licao(k)}
        elim_real = sorted(prev_ids - curr_ids)
        elim_esp = sorted(PISTAS[k - 1].get("eliminados_esperados", []))
        if elim_real != elim_esp:
            _fail(f"Pista {k}: eliminados reais {elim_real} != esperados {elim_esp}.")
        prev_ids = curr_ids

    # Nenhuma pista isolada resolve o caso; retirar qualquer pista deixa > 1 suspeito
    single_counts = {}
    leave_one_out = {}
    for k in range(1, 6):
        c_single = len(filtrar_suspeitos([k]))
        single_counts[k] = c_single
        if c_single <= 1:
            _fail(f"Pista {k} isolada resolve o caso ({c_single} restante).")
        outras = [j for j in range(1, 6) if j != k]
        c_loo = len(filtrar_suspeitos(outras))
        leave_one_out[k] = c_loo
        if c_loo <= 1:
            _fail(f"Sem a Pista {k}, restam apenas {c_loo} suspeito(s) — pista redundante!")

    return (
        f"12 suspeitos, 5 pistas, trajetória {traj}, culpada #{culpado['numero']} {culpado['nome']}, "
        f"leave-one-out={list(leave_one_out.values())}"
    )


# ---------------------------------------------------------------------------
# 2. Motor agnóstico (sem conteúdo fixo da U2 em src/motor/)
# ---------------------------------------------------------------------------
def check_motor_agnosticism() -> str:
    motor_dir = ROOT / "src" / "motor"
    py_files = sorted(motor_dir.glob("*.py"))
    if not py_files:
        _fail("Nenhum módulo encontrado em src/motor/.")

    forbidden_patterns = [
        r"\bfrom\s+src\.caso\b",
        r"\bimport\s+src\.caso\b",
        r"\bfrom\s+\.\.caso\b",
        r"\bfrom\s+src\.licao",
        r"\bmochila da Mei\b",
    ]
    for path in py_files:
        txt = path.read_text(encoding="utf-8")
        for pat in forbidden_patterns:
            if re.search(pat, txt):
                _fail(f"src/motor/{path.name} contém referência fixa à U2 ({pat}).")
    return f"{len(py_files)} ficheiro(s) em src/motor/ livres de conteúdo fixo da U2"


# ---------------------------------------------------------------------------
# 3. Anti-padrões nas chaves de resposta
# ---------------------------------------------------------------------------
def _assert_no_pattern(label: str, seq: Sequence[Any]) -> None:
    n = len(seq)
    if n < 4:
        return
    if len(set(seq)) == 1:
        _fail(f"{label}: todas as respostas são iguais ({seq}).")

    # Alternância estrita (ex.: A, B, A, B ou 0, 1, 0, 1)
    if len(set(seq)) == 2 and all(seq[i] != seq[i - 1] for i in range(1, n)):
        _fail(f"{label}: padrão alternado detetado ({list(seq)}).")

    # Ciclo periódico exato de comprimento 2 ou 3
    for period in (2, 3):
        if n >= 2 * period and all(seq[i] == seq[i - period] for i in range(period, n)):
            _fail(f"{label}: ciclo fixo de período {period} detetado ({list(seq)}).")

    # Sequência estritamente consecutiva (ex.: A,B,C,D,E ou 0,1,2,3,4)
    mapped: List[int] = []
    for item in seq:
        if isinstance(item, int):
            mapped.append(item)
        elif isinstance(item, str) and len(item) == 1 and item.isalpha():
            mapped.append(ord(item.upper()))
        else:
            break
    if len(mapped) == n:
        diffs = [mapped[i] - mapped[i - 1] for i in range(1, n)]
        if set(diffs) == {1} or set(diffs) == {-1}:
            _fail(f"{label}: ordem sequencial previsível detetada ({list(seq)}).")


def check_answer_keys() -> str:
    from src import LICOES
    from src.caso import PISTAS, resolver_ate_licao

    checked_blocks = 0
    for licao in LICOES:
        lic_id = str(licao.get("id", "licao"))
        exs = list(licao.get("exercicios_ficha", []))
        nums = [int(e["numero"]) for e in exs]
        if nums != list(range(1, len(exs) + 1)):
            _fail(f"{lic_id}: numeração dos exercícios inválida ({nums}).")

        has_draw_face = False
        for ex in exs:
            ex_id = f"{lic_id}/E{ex['numero']}"
            tipo = str(ex["tipo"])

            if tipo == "escolha_dupla":
                itens = list(ex["itens"])
                idxs = [int(it["correta_indice"]) for it in itens]
                _assert_no_pattern(ex_id, idxs)
                first_words = [str(it["opcoes"][0]).strip().lower() for it in itens]
                if len(set(first_words)) == 1:
                    _fail(f"{ex_id}: a mesma palavra aparece sempre em 1.º lugar ({first_words[0]}).")
                for it in itens:
                    op_certa = it["opcoes"][int(it["correta_indice"])]
                    if op_certa != it["resposta_pt"]:
                        _fail(f"{ex_id} ({it['alinea']}): correta_indice não coincide com resposta_pt.")
                checked_blocks += 1

            elif tipo == "associacao":
                opcoes = list(ex["opcoes"])
                itens = list(ex["itens"])
                if len(opcoes) != len(itens) + 1:
                    _fail(
                        f"{ex_id}: tarefa de associação deve ter +1 opção extra "
                        f"(opcoes={len(opcoes)}, itens={len(itens)})."
                    )
                letras_validas = {str(o["letra"]) for o in opcoes}
                respostas = [str(it["resposta_letra"]) for it in itens]
                if len(set(respostas)) != len(respostas) or not set(respostas).issubset(letras_validas):
                    _fail(f"{ex_id}: respostas de associação inválidas ou repetidas ({respostas}).")
                sobra = letras_validas - set(respostas)
                if sobra != {str(ex.get("distrator_letra"))}:
                    _fail(f"{ex_id}: distrator real {sobra} != distrator_letra {ex.get('distrator_letra')}.")
                _assert_no_pattern(ex_id, respostas)
                checked_blocks += 1

            elif tipo == "banco_palavras":
                banco = [str(p) for p in ex["banco"]]
                itens = list(ex["itens"])
                if len(banco) != len(itens) + 1:
                    _fail(
                        f"{ex_id}: banco de palavras deve ter +1 palavra extra "
                        f"(banco={len(banco)}, itens={len(itens)})."
                    )
                respostas = [str(it["resposta_pt"]) for it in itens]
                if len(set(respostas)) != len(respostas) or not set(respostas).issubset(set(banco)):
                    _fail(f"{ex_id}: respostas do banco inválidas ou repetidas ({respostas}).")
                sobra_pal = set(banco) - set(respostas)
                if sobra_pal != {str(ex.get("palavra_extra"))}:
                    _fail(f"{ex_id}: palavra extra real {sobra_pal} != {ex.get('palavra_extra')}.")
                bank_idxs = [banco.index(r) for r in respostas]
                _assert_no_pattern(ex_id, bank_idxs)
                checked_blocks += 1

            elif tipo == "desenhar_rosto":
                has_draw_face = True
                if not ex.get("retrato_alvo") or len(ex.get("lista_verificacao_aluno", [])) < 3:
                    _fail(f"{ex_id}: tarefa desenhar_rosto incompleta.")
                checked_blocks += 1

            elif tipo == "eliminar_suspeitos":
                p_num = int(licao["pista_numero"])
                esperados = sorted(PISTAS[p_num - 1]["eliminados_esperados"])
                sol_ids = sorted(str(x["suspeito_id"]) for x in ex["eliminados_solucao"])
                if sol_ids != esperados:
                    _fail(f"{ex_id}: eliminados_solucao {sol_ids} != pista {esperados}.")
                rest_real = len(resolver_ate_licao(p_num))
                if int(ex["resposta_restantes"]) != rest_real:
                    _fail(f"{ex_id}: resposta_restantes {ex['resposta_restantes']} != {rest_real}.")
                checked_blocks += 1

        if int(licao.get("numero", 0)) == 1 and not has_draw_face:
            _fail("Lição 1 tem de incluir a tarefa especial «desenhar_rosto».")

        rondas = list(licao.get("rondas_equipas", []))
        if rondas:
            r_idxs = [int(r["correta_indice"]) for r in rondas]
            _assert_no_pattern(f"{lic_id}/rondas_equipas", r_idxs)
            checked_blocks += 1

    return f"{checked_blocks} blocos de exercícios/rondas validados sem padrões de chave"


# ---------------------------------------------------------------------------
# 4. Zero fugas em ficha-aluno.pdf + verificação de ficha-solucoes.pdf
# ---------------------------------------------------------------------------
def check_pdfs_and_leaks() -> str:
    import pypdf
    from src import LICAO_1
    from src.caso import SUSPEITOS

    aluno_pdf = ROOT / "output" / "ficha-aluno.pdf"
    sol_pdf = ROOT / "output" / "ficha-solucoes.pdf"
    if not aluno_pdf.exists():
        _fail(f"Ficheiro em falta: {aluno_pdf}")
    if not sol_pdf.exists():
        _fail(f"Ficheiro em falta: {sol_pdf}")

    r_aluno = pypdf.PdfReader(str(aluno_pdf))
    r_sol = pypdf.PdfReader(str(sol_pdf))
    n_aluno = len(r_aluno.pages)
    n_sol = len(r_sol.pages)
    if n_aluno < 2:
        _fail(f"ficha-aluno.pdf tem apenas {n_aluno} página(s).")
    if n_aluno != n_sol:
        _fail(f"Contagem de páginas diferente: aluno={n_aluno} vs soluções={n_sol}.")

    for label, reader in (("ficha-aluno.pdf", r_aluno), ("ficha-solucoes.pdf", r_sol)):
        for idx, page in enumerate(reader.pages, start=1):
            w = float(page.mediabox.width)
            h = float(page.mediabox.height)
            if abs(w - 595.28) > 3.0 or abs(h - 841.89) > 3.0:
                _fail(f"{label} p.{idx} não está em formato A4 ({w:.1f}x{h:.1f} pt).")

    txt_aluno = "\n".join((p.extract_text() or "") for p in r_aluno.pages)
    txt_sol = "\n".join((p.extract_text() or "") for p in r_sol.pages)
    norm_aluno = re.sub(r"\s+", " ", txt_aluno)
    norm_sol = re.sub(r"\s+", " ", txt_sol)

    # Cabeçalho obrigatório e 12 suspeitos presentes
    for req in ("Escola Luso-Chinesa Técnico-Profissional", "Nome:", "Turma:", "Data:"):
        if req not in norm_aluno:
            _fail(f"ficha-aluno.pdf não contém o elemento obrigatório do cabeçalho: {req!r}")
    for s in SUSPEITOS:
        if str(s["nome"]) not in norm_aluno:
            _fail(f"Suspeito {s['nome']} não aparece em ficha-aluno.pdf.")

    # Proibição de caracteres chineses na ficha impressa (Secção 6)
    if re.search(r"[\u4e00-\u9fff]", norm_aluno) or re.search(r"[\u4e00-\u9fff]", norm_sol):
        _fail("As fichas impressas em PDF devem estar apenas em português (encontrado texto em chinês).")

    # Proibição de fugas de soluções no PDF do aluno
    forbidden_leaks: List[str] = [
        "SOLUÇÕES",
        "VERSÃO DO PROFESSOR",
        "Nota para o professor",
        "Modelo: Artur",
        "Ainda faltam 8 suspeitos",
        "ainda há 8 suspeitos",
        "Cumpre todas as 5 pistas",
    ]
    for ex in LICAO_1["exercicios_ficha"]:
        if ex.get("nota_professor_pt"):
            forbidden_leaks.append(str(ex["nota_professor_pt"])[:40])
        if ex["tipo"] == "eliminar_suspeitos":
            for sol in ex["eliminados_solucao"]:
                forbidden_leaks.append(str(sol["motivo_curto_pt"]))
        for it in ex.get("itens", []):
            if it.get("explicacao_pt"):
                forbidden_leaks.append(str(it["explicacao_pt"])[:40])

    # Linhas futuras do cartão (lições 2 a 5) não podem aparecer na ficha da Lição 1
    for s in SUSPEITOS:
        for k in (2, 3, 4, 5):
            snippet = str(s["linhas_cartao"][k])[:36]
            forbidden_leaks.append(snippet)

    for leak in forbidden_leaks:
        clean_leak = re.sub(r"\s+", " ", leak).strip()
        if clean_leak and clean_leak in norm_aluno:
            _fail(f"Fuga de resposta/spoiler detetada em ficha-aluno.pdf: {clean_leak!r}")

    # Confirmar que ficha-solucoes.pdf contém efetivamente as soluções
    for must_have in ("VERSÃO DO PROFESSOR", "SOLUÇÕES", "Nota para o professor", "Modelo: Artur"):
        if must_have not in norm_sol:
            _fail(f"ficha-solucoes.pdf não contém marcador esperado: {must_have!r}")

    return f"ficha-aluno.pdf ({n_aluno} pág., 0 fugas) e ficha-solucoes.pdf ({n_sol} pág.) verificados"


# ---------------------------------------------------------------------------
# 5. Auditoria DOM em Chrome headless (zero overflow + font-size >= 12pt / 16px)
# ---------------------------------------------------------------------------
PAPER_DOM_AUDIT_JS = r"""
<script>
window.addEventListener('load', () => {
  const report = { pages: 0, overflows: [], smallFonts: [] };
  const folhas = document.querySelectorAll('.folha');
  report.pages = folhas.length;

  folhas.forEach((f, idx) => {
    const pNum = idx + 1;
    if (f.scrollHeight > f.clientHeight + 1 || f.scrollWidth > f.clientWidth + 1) {
      report.overflows.push(
        `p${pNum}:folha(${f.scrollWidth}x${f.scrollHeight}>${f.clientWidth}x${f.clientHeight})`
      );
    }
    const rod = f.querySelector('.rodape');
    const corpo = f.querySelector('.corpo');
    if (rod && corpo) {
      const lim = rod.getBoundingClientRect().top;
      let maxBottom = 0;
      Array.from(corpo.children).forEach(ch => {
        const b = ch.getBoundingClientRect().bottom;
        if (b > maxBottom) maxBottom = b;
      });
      if (maxBottom > lim + 1.5) {
        report.overflows.push(`p${pNum}:corpo_invade_rodape(+${Math.round(maxBottom - lim)}px)`);
      }
    }

    const walker = document.createTreeWalker(f, NodeFilter.SHOW_TEXT, null);
    let node;
    while ((node = walker.nextNode())) {
      if (!node.nodeValue || !node.nodeValue.trim()) continue;
      const el = node.parentElement;
      if (!el || el.closest('svg')) continue;
      const cs = window.getComputedStyle(el);
      if (cs.display === 'none' || cs.visibility === 'hidden') continue;
      const px = parseFloat(cs.fontSize);
      if (px < 15.9) {
        report.smallFonts.push(
          `p${pNum}:<${el.tagName.toLowerCase()}>=${px.toFixed(2)}px("${node.nodeValue.trim().slice(0, 24)}")`
        );
      }
    }
  });

  document.body.setAttribute('data-paper-audit', JSON.stringify(report));
});
</script>
"""


def _audit_paper_html(label: str, html_content: str) -> int:
    injected = html_content.replace("</body>", PAPER_DOM_AUDIT_JS + "\n</body>")
    tmp_base = "/tmp" if Path("/tmp").is_dir() else None
    with tempfile.TemporaryDirectory(dir=tmp_base, prefix="chk-paper-") as tdir:
        troot = Path(tdir)
        tmp_path = troot / "paper.html"
        tmp_path.write_text(injected, encoding="utf-8")
        proc = subprocess.run(
            [
                CHROME,
                "--headless=new",
                "--no-sandbox",
                "--disable-gpu",
                "--disable-dev-shm-usage",
                f"--user-data-dir={troot / 'prof'}",
                "--virtual-time-budget=5000",
                "--window-size=1000,1400",
                "--dump-dom",
                tmp_path.resolve().as_uri(),
            ],
            check=True,
            capture_output=True,
            text=True,
            timeout=60,
        )

    m = re.search(r"data-paper-audit='([^']*)'|data-paper-audit=\"([^\"]*)\"", proc.stdout)
    if not m:
        _fail(f"{label}: não foi possível obter data-paper-audit no Chrome headless.")
    raw = html_unescape(m.group(1) if m.group(1) is not None else m.group(2))
    data: Dict[str, Any] = json.loads(raw)
    if data.get("overflows"):
        _fail(f"{label}: transbordo A4 detetado -> {data['overflows']}")
    if data.get("smallFonts"):
        _fail(f"{label}: elementos com fonte < 12pt (16px) -> {data['smallFonts'][:5]}")
    return int(data.get("pages", 0))


def html_unescape(s: str) -> str:
    import html as _html

    return _html.unescape(s)


def check_paper_dom_chrome() -> str:
    from src import CASO_META, CORES_U2, GUIA_PERSONAGEM, LICAO_1, PISTAS, SUSPEITOS
    from src.motor.paper import render_ficha_html

    caso_data = {
        "caso_meta": CASO_META,
        "guia": GUIA_PERSONAGEM,
        "cores": CORES_U2,
        "pistas": PISTAS,
        "suspeitos": SUSPEITOS,
    }
    p_aluno = _audit_paper_html("ficha-aluno (HTML)", render_ficha_html(caso_data, LICAO_1, professor=False))
    p_sol = _audit_paper_html("ficha-solucoes (HTML)", render_ficha_html(caso_data, LICAO_1, professor=True))
    return f"Chrome DOM A4 sem transbordo e >= 12pt em todas as páginas (aluno={p_aluno}, soluções={p_sol})"


# ---------------------------------------------------------------------------
# 6. Auditoria offline de output/caso-u2.html
# ---------------------------------------------------------------------------
SCREEN_AUDIT_PRELUDE = r"""
<script>
window.__auditErrors = [];
window.addEventListener('error', function(e) {
  window.__auditErrors.push(String(e.message || e));
});
window.addEventListener('unhandledrejection', function(e) {
  window.__auditErrors.push(String(e.reason || e));
});
</script>
"""

SCREEN_AUDIT_POSTLUDE = r"""
<script>
window.addEventListener('load', function() {
  setTimeout(function() {
    var out = {
      errors: window.__auditErrors || [],
      textLen: (document.body && document.body.innerText ? document.body.innerText.trim().length : 0),
      vw: window.innerWidth,
      vh: window.innerHeight
    };
    document.body.setAttribute('data-screen-audit', JSON.stringify(out));
  }, 400);
});
</script>
"""


def check_screen_html() -> str:
    screen_path = ROOT / "output" / "caso-u2.html"
    if not screen_path.exists():
        _fail(f"Ficheiro interativo em falta: {screen_path}")

    raw_html = screen_path.read_text(encoding="utf-8")
    if len(raw_html) < 2000:
        _fail("output/caso-u2.html parece demasiado curto ou incompleto.")

    # Verificar zero URLs externos (exceto namespaces XML padrão)
    urls = set(re.findall(r"https?://[^\s\"'<>)]+", raw_html))
    ext_urls = sorted(u.rstrip(".,;:") for u in urls if u.rstrip(".,;:") not in ALLOWED_XML_NAMESPACES)
    if ext_urls:
        _fail(f"output/caso-u2.html contém URL(s) externos de rede: {ext_urls[:5]}")

    if re.search(r"<(script|link|img|audio)\b[^>]+(src|href)\s*=\s*['\"]//", raw_html, flags=re.I):
        _fail("output/caso-u2.html contém recursos protocol-relative (//...).")

    # Testar carregamento offline em 1280x800 e 1920x1080
    injected = raw_html
    if "<head>" in injected:
        injected = injected.replace("<head>", "<head>\n" + SCREEN_AUDIT_PRELUDE, 1)
    else:
        injected = SCREEN_AUDIT_PRELUDE + injected
    injected = injected.replace("</body>", SCREEN_AUDIT_POSTLUDE + "\n</body>")

    tmp_base = "/tmp" if Path("/tmp").is_dir() else None
    with tempfile.TemporaryDirectory(dir=tmp_base, prefix="chk-screen-") as tdir:
        troot = Path(tdir)
        tmp_path = troot / "screen.html"
        tmp_path.write_text(injected, encoding="utf-8")
        for w, h in ((1280, 800), (1920, 1080)):
            proc = subprocess.run(
                [
                    CHROME,
                    "--headless=new",
                    "--no-sandbox",
                    "--disable-gpu",
                    "--disable-dev-shm-usage",
                    f"--user-data-dir={troot / f'prof-{w}'}",
                    "--virtual-time-budget=4000",
                    f"--window-size={w},{h}",
                    "--dump-dom",
                    tmp_path.resolve().as_uri(),
                ],
                check=True,
                capture_output=True,
                text=True,
                timeout=60,
            )
            m = re.search(r"data-screen-audit='([^']*)'|data-screen-audit=\"([^\"]*)\"", proc.stdout)
            if not m:
                _fail(f"caso-u2.html ({w}x{h}): não devolveu data-screen-audit.")
            payload = json.loads(html_unescape(m.group(1) if m.group(1) is not None else m.group(2)))
            if payload.get("errors"):
                _fail(f"caso-u2.html ({w}x{h}) gerou erros JS: {payload['errors']}")
            if int(payload.get("textLen", 0)) < 50:
                _fail(f"caso-u2.html ({w}x{h}) renderizou conteúdo vazio.")

    return "caso-u2.html validado (0 URLs externos, 0 erros JS em 1280x800 e 1920x1080)"


def run_all_checks(skip_screen: bool = False) -> bool:
    checks = [
        ("Lógica do caso (12 suspeitos / 5 pistas)", check_case_logic),
        ("Motor agnóstico (src/motor/)", check_motor_agnosticism),
        ("Anti-padrões nas chaves de resposta", check_answer_keys),
        ("Auditoria DOM A4 (overflow e >= 12pt)", check_paper_dom_chrome),
        ("PDFs e zero fugas (ficha-aluno / solucoes)", check_pdfs_and_leaks),
    ]
    if not skip_screen:
        checks.append(("Ecrã offline (output/caso-u2.html)", check_screen_html))

    ok = True
    for nome, fn in checks:
        try:
            detalhe = fn()
            print(f"[OK]   {nome}: {detalhe}")
        except Exception as exc:
            ok = False
            print(f"[ERRO] {nome}: {exc}", file=sys.stderr)
    return ok


def main() -> None:
    parser = argparse.ArgumentParser(description="Valida o caso, as fichas A4 e o ecrã HTML.")
    parser.add_argument(
        "--skip-screen",
        action="store_true",
        help="Executa apenas validações de dados e PDFs (útil durante desenvolvimento parcial).",
    )
    args = parser.parse_args()
    if not run_all_checks(skip_screen=args.skip_screen):
        sys.exit(1)
    print("Todas as verificações passaram com sucesso.")


if __name__ == "__main__":
    main()
