"""Motor interativo cliente (JS) 100% agnóstico e offline para o ecrã do professor.

Lê apenas `window.CASO_APP` injetado no HTML; zero URLs externos, zero caixas
bloqueantes (`confirm`/`alert`), persistência localStorage para o quadro de suspeitos.
"""
from __future__ import annotations


def get_screen_js() -> str:
    """Devolve o código JavaScript da aplicação de sala de aula."""
    return r"""
(function(){
  const D = window.CASO_APP || {};
  const meta = D.caso_meta || {}, lic = D.licao || {}, guia = D.guia || {};
  const pistas = D.pistas || [], suspeitos = D.suspeitos || [], cores = D.cores || {};
  const builder = D.construtor || {}, opcoesB = builder.opcoes || {};
  const storageKey = "caso_elim_" + (meta.id || "unid");

  const gancho = lic.gancho_proxima_licao ? [{
    id: "GANCHO", tipo: "gancho",
    titulo_pt: lic.gancho_proxima_licao.titulo_pt, titulo_zh: lic.gancho_proxima_licao.titulo_zh,
    fala_guia_pt: lic.gancho_proxima_licao.texto_pt, fala_guia_zh: lic.gancho_proxima_licao.texto_zh,
    destaque_pt: lic.gancho_proxima_licao.texto_pt, destaque_zh: lic.gancho_proxima_licao.texto_zh,
    cartoes_revelar: []
  }] : [];
  const slides = (lic.slides_ensinar || []).concat(gancho);

  let mode = "ensinar", slideIdx = 0, zhOn = false, zoomEx = null;
  let slideOpen = {}, fichaOpen = {}, quizRound = 0, quizPick = {};
  let teamCount = 2, teamScores = [0, 0, 0, 0];
  let elimSet = new Set();
  try {
    const raw = JSON.parse(localStorage.getItem(storageKey) || "[]");
    if (Array.isArray(raw)) raw.forEach(id => elimSet.add(String(id)));
  } catch(e) {}
  function saveElim() {
    try { localStorage.setItem(storageKey, JSON.stringify(Array.from(elimSet))); } catch(e) {}
  }

  const initB = builder.estado_inicial || {};
  let bState = {
    genero: initB.genero || "f",
    altura: String(initB.altura || "alta").indexOf("baix") !== -1 ? "baixo" : "alto",
    constituicao: String(initB.constituicao || "magra").indexOf("fort") !== -1 ? "forte" : (String(initB.constituicao || "").indexOf("gord") !== -1 ? "gordo" : "magro"),
    cabelo_comprimento: initB.cabelo_comprimento || "comprido",
    cabelo_forma: initB.cabelo_forma || "ondulado",
    cabelo_cor: initB.cabelo_cor || "escuro",
    olhos: initB.olhos || "castanhos",
    oculos: Boolean(initB.oculos),
    pelos_faciais: initB.pelos_faciais || "nenhum",
    peca_roupa: initB.peca_roupa || "camisola",
    cor_roupa: initB.cor_roupa || "preto"
  };

  const esc = s => String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
  const audBtn = (txt, label) => txt ? `<button type="button" class="aud-btn" data-speak="${esc(txt)}" onclick="event.stopPropagation();window.playPT(this)">🔊 ${label || "Ouvir"}</button>` : "";

  function activeStepKey() {
    if (mode === "ficha") return "ficha";
    if (mode === "caso") return "caso";
    if (mode === "ensinar") {
      if (slideIdx === 0) return "pista";
      if (gancho.length && slideIdx === slides.length - 1) return "gancho";
      return "ensinar";
    }
    return "";
  }

  window.CASO_UI = {
    setMode(m) { mode = m; render(); },
    goStep(k) {
      if (k === "pista") { mode = "ensinar"; slideIdx = 0; }
      else if (k === "ensinar") { mode = "ensinar"; slideIdx = slides.length > 1 ? 1 : 0; }
      else if (k === "ficha") { mode = "ficha"; }
      else if (k === "caso") { mode = "caso"; }
      else if (k === "gancho") { mode = "ensinar"; slideIdx = Math.max(0, slides.length - 1); }
      render();
    },
    toggleZh() {
      zhOn = !zhOn;
      document.body.classList.toggle("show-zh", zhOn);
      renderTop();
    },
    stepSlide(d) { slideIdx = Math.max(0, Math.min(slides.length - 1, slideIdx + d)); render(); },
    togSlideItem(k) { slideOpen[k] = !slideOpen[k]; render(); },
    revSlideAll() {
      const s = slides[slideIdx] || {};
      ((s.tabela_conjugacao && s.tabela_conjugacao.linhas) || []).forEach((_, i) => slideOpen[`s${slideIdx}_t${i}`] = true);
      (s.cartoes_revelar || []).forEach((_, i) => slideOpen[`s${slideIdx}_c${i}`] = true);
      render();
    },
    setTrait(k, v) { bState[k] = v; render(); },
    randomPerson() {
      const pick = arr => arr[Math.floor(Math.random() * arr.length)];
      Object.keys(opcoesB).forEach(k => { const a = opcoesB[k]; if (Array.isArray(a) && a.length) bState[k] = pick(a).id; });
      if (bState.genero === "f" && Math.random() < 0.85) bState.pelos_faciais = "nenhum";
      render();
    },
    togSuspect(id) {
      const k = String(id);
      if (elimSet.has(k)) elimSet.delete(k); else elimSet.add(k);
      saveElim(); render();
    },
    resetCaso() { elimSet.clear(); saveElim(); render(); },
    togBlank(id) { fichaOpen[id] = !fichaOpen[id]; render(); },
    revExAll(exNum, openState) {
      (lic.exercicios_ficha || []).filter(e => !exNum || e.numero === exNum).forEach(e => {
        for (let i = 0; i < 12; i++) fichaOpen[`E${e.numero}-${i}`] = openState;
      });
      render();
    },
    openZoom(n) { zoomEx = n; render(); },
    closeZoom() { zoomEx = null; render(); },
    setTeams(n) { teamCount = n; render(); },
    addScore(i, d) { teamScores[i] = Math.max(0, teamScores[i] + d); render(); },
    resetScores() { teamScores = [0, 0, 0, 0]; quizPick = {}; render(); },
    stepQuiz(d) {
      const r = lic.rondas_equipas || [];
      quizRound = Math.max(0, Math.min(r.length - 1, quizRound + d)); render();
    },
    pickQuiz(oi) { quizPick[quizRound] = oi; render(); }
  };

  function renderTop() {
    const btnZh = document.getElementById("btn-zh");
    if (btnZh) {
      btnZh.className = "zh-toggle" + (zhOn ? " active" : "");
      btnZh.textContent = zhOn ? "繁體中文: ON" : "繁體中文: OFF";
    }
    document.querySelectorAll(".mode-tab").forEach(b => b.classList.toggle("active", b.dataset.mode === mode));
    const sk = activeStepKey();
    document.querySelectorAll(".step-pill").forEach(b => b.classList.toggle("active", b.dataset.step === sk));
  }

  function renderEnsinar() {
    const s = slides[slideIdx] || {};
    const conj = s.tabela_conjugacao ? `<table class="conj-table"><thead><tr><th>Pronome</th><th>Verbo (${esc(s.tabela_conjugacao.verbo)})</th><th>Exemplo</th></tr></thead><tbody>` +
      s.tabela_conjugacao.linhas.map((l, i) => {
        const k = `s${slideIdx}_t${i}`, open = !!slideOpen[k];
        return `<tr><td><strong>${esc(l.pronome)}</strong></td><td><span class="conj-verb${open ? " is-open" : ""}" onclick="CASO_UI.togSlideItem('${k}')">${esc(l.forma)}</span></td><td>${esc(l.exemplo_pt)} ${audBtn(l.exemplo_pt, "")}<div class="zh">${esc(l.zh_mo)}</div></td></tr>`;
      }).join("") + `</tbody></table>` : "";
    const cards = (s.cartoes_revelar || []).length ? `<div class="rev-grid">` + s.cartoes_revelar.map((c, i) => {
      const k = `s${slideIdx}_c${i}`, open = !!slideOpen[k];
      return `<div class="rev-card${open ? " is-open" : ""}" onclick="CASO_UI.togSlideItem('${k}')"><div class="rev-front"><span>${esc(c.frente_pt)}</span><span class="rev-hint">${open ? "▲" : "Tocar ▼"}</span></div><div class="rev-back">${esc(c.verso_pt)} ${audBtn(c.verso_pt, "")}<div class="zh">${esc(c.zh_mo)}</div></div></div>`;
    }).join("") + `</div>` : "";
    return `<div class="guide-bar">${guia.svg || ""}<div class="guide-speech">${esc(s.fala_guia_pt || guia.saudacao_pt)}<div class="zh">${esc(s.fala_guia_zh || guia.saudacao_zh)}</div></div>${audBtn(s.fala_guia_pt || guia.saudacao_pt, "Voz")}</div>
    <div class="slide-card"><div class="slide-head"><div><h2 class="slide-title">${esc(s.titulo_pt)}</h2><div class="zh">${esc(s.titulo_zh)}</div></div><button type="button" class="btn-warn" onclick="CASO_UI.revSlideAll()">Revelar ecrã</button></div>
    ${s.destaque_pt ? `<div class="clue-highlight">${esc(s.destaque_pt)} ${audBtn(s.destaque_pt, "Ouvir")}<div class="zh">${esc(s.destaque_zh)}</div></div>` : ""}${conj}${cards}
    <div class="slide-nav"><button type="button" onclick="CASO_UI.stepSlide(-1)" ${slideIdx === 0 ? "disabled" : ""}>◀ Anterior</button><span><strong>Ecrã ${slideIdx + 1} de ${slides.length}</strong></span><div style="display:flex;gap:8px"><button type="button" onclick="CASO_UI.setMode('ficha')">Ir para a Ficha</button><button type="button" class="btn-primary" onclick="CASO_UI.stepSlide(1)" ${slideIdx >= slides.length - 1 ? "disabled" : ""}>Seguinte ▶</button></div></div></div>`;
  }

  function renderMontar() {
    const g = bState.genero === "m" ? "m" : "f", pron = g === "m" ? "Ele" : "Ela";
    const fOpt = (arr, id) => (arr || []).find(x => x.id === id) || (arr || [])[0] || {};
    const altW = fOpt(opcoesB.altura, bState.altura)[g] || bState.altura;
    const corpW = fOpt(opcoesB.constituicao, bState.constituicao)[g] || bState.constituicao;
    const pelosFr = fOpt(opcoesB.pelos_faciais, bState.pelos_faciais).frase_pt || "";
    const peca = fOpt(opcoesB.peca_roupa, bState.peca_roupa);
    const cor = cores[bState.cor_roupa] || {};
    const agrKey = (peca.genero || "f") + (peca.numero || "s");
    const corW = cor[agrKey] || bState.cor_roupa;
    const tag = ({ms:"masc. sing.", fs:"fem. sing.", mp:"masc. pl.", fp:"fem. pl."}[agrKey] || "") + (cor.invariavel ? " · invariável" : "");
    const hairHtml = bState.cabelo_comprimento === "careca"
      ? `<span class="agr-inv">${pron} é careca.</span> <small>(verbo SER)</small>`
      : (bState.cabelo_comprimento === "rabo-de-cavalo" ? `Tem o cabelo <strong>${esc(bState.cabelo_cor)}</strong> e <strong>${esc(bState.cabelo_forma)}</strong>, com rabo-de-cavalo.` : `Tem o cabelo <strong>${esc(bState.cabelo_comprimento)}</strong>, <strong>${esc(bState.cabelo_forma)}</strong> e <strong>${esc(bState.cabelo_cor)}</strong>.`);
    const plain = `${pron} é ${altW} e ${corpW}. ${bState.cabelo_comprimento === "careca" ? pron + " é careca." : "Tem o cabelo " + bState.cabelo_cor + "."} Tem os olhos ${bState.olhos}. ${bState.oculos ? "Usa óculos." : "Não usa óculos."} ${pelosFr} Usa ${peca.artigo_nome || ""} ${corW}.`;
    const groups = [
      ["genero","Género"],["altura","Altura (SER)"],["constituicao","Constituição (SER)"],
      ["cabelo_comprimento","Cabelo · Comprimento"],["cabelo_forma","Cabelo · Forma"],["cabelo_cor","Cabelo · Cor"],
      ["olhos","Olhos (TER)"],["oculos","Óculos (USAR)"],["pelos_faciais","Barba / Bigode"],["peca_roupa","Roupa"],["cor_roupa","Cor da roupa"]
    ].map(([k, lbl]) => `<div class="opt-box"><div class="opt-label">${lbl}</div><div class="pill-row">` + (opcoesB[k] || []).map(o => {
      const on = bState[k] === o.id, txt = o.pt || o.artigo_nome || o[g] || o.ms || String(o.id);
      const valJs = typeof o.id === "boolean" ? String(o.id) : `'${esc(o.id)}'`;
      const sw = o.hex ? `<span class="swatch" style="background:${esc(o.hex)}"></span>` : "";
      return `<button type="button" class="pill-btn${on ? " active" : ""}" onclick="CASO_UI.setTrait('${k}',${valJs})">${sw}${esc(txt)}<span class="zh">${esc(o.zh_mo || "")}</span></button>`;
    }).join("") + `</div></div>`).join("");
    const svg = window.renderFullPersonSVG ? window.renderFullPersonSVG(bState, cores) : "";
    return `<div class="builder-layout"><div class="builder-stage">${svg}<div style="display:flex;gap:8px;justify-content:center;flex-wrap:wrap"><button type="button" class="btn-warn" onclick="CASO_UI.randomPerson()">🎲 Aleatório</button>${audBtn(plain, "Ouvir frases")}</div></div>
    <div><div class="live-sentences"><div>1. ${pron} é <span class="agr-chip">${esc(altW)}</span> e <span class="agr-chip">${esc(corpW)}</span>.</div><div>2. ${hairHtml}</div><div>3. Tem os olhos <strong>${esc(bState.olhos)}</strong>. ${bState.oculos ? "Usa óculos." : "Não usa óculos."} ${esc(pelosFr)}</div><div>4. Usa <span class="${cor.invariavel ? "agr-inv" : "agr-chip"}">${esc(peca.artigo_nome)} ${esc(corW)}</span> <small>(${tag})</small>.</div></div><div class="opt-groups">${groups}</div></div></div>`;
  }

  function renderCaso() {
    const pMax = Number(lic.pista_numero || 1), pista = pistas.find(p => p.numero === pMax) || pistas[0] || {};
    const restam = suspeitos.length - elimSet.size;
    return `<div class="clue-banner"><div style="flex:1"><strong>${esc(pista.titulo_pt)}</strong> — ${esc(pista.fonte_pt)}<div style="font-size:1.25rem;font-weight:800;color:var(--primary);margin-top:4px">${esc(pista.texto_pt)} ${audBtn(pista.texto_pt, "Ouvir pista")}</div><div class="zh">${esc(pista.titulo_zh)} · ${esc(pista.texto_zh)}</div></div>
    <div style="text-align:right"><div style="font-size:1.2rem;font-weight:800;margin-bottom:6px">Ficam: <span style="color:var(--ok)">${restam}</span> / ${suspeitos.length}</div><button type="button" id="btn-reset-caso" class="btn-warn" onclick="CASO_UI.resetCaso()">↺ Repor quadro (nova turma)</button></div></div>
    <div class="suspect-grid">` + suspeitos.map(s => {
      const out = elimSet.has(String(s.id));
      let lines = "";
      for (let k = 1; k <= pMax; k++) {
        const pt = (s.linhas_cartao && (s.linhas_cartao[k] || s.linhas_cartao[String(k)])) || "";
        const zh = (s.linhas_cartao_zh && (s.linhas_cartao_zh[k] || s.linhas_cartao_zh[String(k)])) || "";
        if (pt) lines += `<div class="suspect-line">${esc(pt)} ${audBtn(pt, "")}<div class="zh">${esc(zh)}</div></div>`;
      }
      return `<div class="suspect-card${out ? " is-eliminated" : ""}" data-suspect-id="${esc(s.id)}" onclick="CASO_UI.togSuspect('${esc(s.id)}')"><span class="elim-stamp">RISCADO</span><div class="suspect-top">${s.svg_cor || ""}<div><span class="suspect-num">N.º ${s.numero}</span><div class="suspect-name">${esc(s.nome)}</div><div style="font-size:0.86rem;color:var(--muted)">${esc(s.papel_pt)}<span class="zh">${esc(s.papel_zh)}</span></div></div></div>${lines}</div>`;
    }).join("") + `</div>`;
  }

  function renderExBody(ex) {
    const blank = (idx, ans) => { const id = `E${ex.numero}-${idx}`, on = !!fichaOpen[id]; return `<span class="ficha-blank${on ? " is-open" : ""}" data-blank="${id}" onclick="CASO_UI.togBlank('${id}')">${esc(ans)}</span>`; };
    if (ex.tipo === "escolha_dupla") return ex.itens.map((it, i) => `<p><strong>${esc(it.alinea)})</strong> ${esc(it.antes_pt)} [${esc(it.opcoes.join(" / "))}] → ${blank(i, it.resposta_pt)} ${esc(it.depois_pt)}</p>`).join("");
    if (ex.tipo === "associacao") return `<div class="word-bank">` + ex.opcoes.map(o => `<span><strong>${esc(o.letra)})</strong> ${esc(o.texto_pt)}</span>`).join(" · ") + `</div>` + ex.itens.map((it, i) => `<p><strong>${it.numero_item}.</strong> ${esc(it.descricao_pt)} ${blank(i, it.resposta_letra)}</p>`).join("");
    if (ex.tipo === "banco_palavras") return `<div class="word-bank">` + ex.banco.map(w => `<span>${esc(w)}</span>`).join(" · ") + `</div>` + ex.itens.map((it, i) => `<p><strong>${esc(it.alinea)})</strong> ${esc(it.antes_pt)} ${blank(i, it.resposta_pt)}${esc(it.depois_pt)}</p>`).join("");
    if (ex.tipo === "desenhar_rosto") {
      const show = !!fichaOpen[`E${ex.numero}-0`];
      return `<div class="draw-grid"><div><div class="clue-highlight" style="font-size:1.15rem">${esc(ex.descricao_cartao_pt)} ${audBtn(ex.descricao_cartao_pt, "Ouvir")}</div><div class="zh">${esc(ex.descricao_cartao_zh)}</div><ul>` + (ex.lista_verificacao_aluno || []).map(li => `<li>${esc(li)}</li>`).join("") + `</ul><button type="button" class="btn-warn" onclick="CASO_UI.togBlank('E${ex.numero}-0')">${show ? "Esconder modelo" : "Mostrar retrato-modelo"}</button></div><div class="draw-frame">${show ? (ex.svg_alvo || "") : (ex.svg_vazio || "")}<div style="font-size:0.85rem;font-weight:700">${show ? "Modelo de resposta" : "Moldura do aluno"}</div></div></div>`;
    }
    if (ex.tipo === "eliminar_suspeitos") return (ex.eliminados_solucao || []).map((el, i) => `<p><strong>Saída ${i + 1}:</strong> ${blank(i, `N.º ${el.numero} ${el.nome} — ${el.motivo_curto_pt}`)}</p>`).join("") + `<p><strong>${esc(ex.pergunta_final_pt)}</strong> ${blank(9, String(ex.resposta_restantes) + " suspeitos")}</p>`;
    return "";
  }

  function renderFicha() {
    const cab = lic.cabecalho_ficha || {}, exs = lic.exercicios_ficha || [];
    const anyOpen = Object.values(fichaOpen).some(Boolean);
    const zEx = exs.find(e => e.numero === zoomEx);
    const modal = zEx ? `<div id="zoom-modal" class="zoom-backdrop open" onclick="if(event.target===this)CASO_UI.closeZoom()"><div class="zoom-dialog"><div class="ficha-ex-head"><h2 style="margin:0">${zEx.numero}. ${esc(zEx.titulo_pt)}</h2><div style="display:flex;gap:8px"><button type="button" class="btn-warn" onclick="CASO_UI.revExAll(${zEx.numero},true)">Revelar exercício</button><button type="button" class="btn-primary" id="btn-close-zoom" onclick="CASO_UI.closeZoom()">✕ Fechar ampliação</button></div></div><p><em>${esc(zEx.instrucao_pt)}</em></p><div class="zh">${esc(zEx.instrucao_zh)}</div>${renderExBody(zEx)}</div></div>` : `<div id="zoom-modal" class="zoom-backdrop"></div>`;
    return `<div class="ficha-toolbar"><div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center"><strong>🔍 Ampliar:</strong>` + exs.map(e => `<button type="button" data-zoom-ex="${e.numero}" onclick="CASO_UI.openZoom(${e.numero})">Ex. ${e.numero}</button>`).join("") + `</div><div style="display:flex;gap:8px"><button type="button" id="btn-ficha-reveal-all" class="btn-ok" onclick="CASO_UI.revExAll(0,${!anyOpen})">${anyOpen ? "Esconder todas" : "Revelar tudo"}</button><button type="button" onclick="CASO_UI.setMode('caso')">Ir para O Caso ▶</button></div></div>
    <div class="ficha-sheet"><div class="ficha-header"><div style="font-weight:800">${esc(cab.escola)}</div><div style="font-size:1.15rem;font-weight:800;margin:4px 0">${esc(cab.titulo_documento)}</div></div>` +
    exs.map(e => `<section class="ficha-ex" data-ex-num="${e.numero}"><div class="ficha-ex-head"><h3 style="margin:0">${e.numero}. ${esc(e.titulo_pt)} <span class="zh">${esc(e.titulo_zh)}</span></h3><button type="button" class="btn-warn" onclick="CASO_UI.openZoom(${e.numero})">🔍 Ampliar exercício</button></div><p style="margin:4px 0 10px;color:var(--muted)">${esc(e.instrucao_pt)}<span class="zh">${esc(e.instrucao_zh)}</span></p>${renderExBody(e)}</section>`).join("") + `</div>${modal}`;
  }

  function renderEquipas() {
    const rondas = lic.rondas_equipas || [], q = rondas[quizRound] || {}, picked = quizPick[quizRound];
    let cards = "";
    for (let i = 0; i < teamCount; i++) cards += `<div class="team-card"><strong>Equipa ${i + 1}</strong><div class="team-score">${teamScores[i]}</div><div style="display:flex;gap:8px;justify-content:center"><button type="button" onclick="CASO_UI.addScore(${i},-1)">−1</button><button type="button" class="btn-primary" onclick="CASO_UI.addScore(${i},1)">+1 ponto</button></div></div>`;
    return `<div class="ficha-toolbar"><div style="display:flex;gap:6px;align-items:center"><strong>Equipas:</strong>` + [1,2,3,4].map(n => `<button type="button" class="${teamCount===n?"btn-primary":""}" onclick="CASO_UI.setTeams(${n})">${n}</button>`).join("") + `</div><button type="button" class="btn-warn" onclick="CASO_UI.resetScores()">↺ Repor pontos</button></div>
    <div class="teams-grid">${cards}</div>
    ${q.pergunta_pt ? `<div class="slide-card"><div class="slide-head"><div><span class="suspect-num">${esc(q.categoria_pt)}</span><span class="zh">${esc(q.categoria_zh)}</span><h3 style="font-size:1.45rem;margin:8px 0">${esc(q.pergunta_pt)} ${audBtn(q.pergunta_pt, "Ouvir")}</h3><div class="zh">${esc(q.pergunta_zh)}</div></div><span><strong>Ronda ${quizRound + 1} / ${rondas.length}</strong></span></div>` +
    (q.opcoes || []).map((op, oi) => {
      const cls = picked == null ? "" : (oi === q.correta_indice ? " correct" : (oi === picked ? " wrong" : ""));
      return `<button type="button" class="quiz-opt${cls}" onclick="CASO_UI.pickQuiz(${oi})"><strong>${String.fromCharCode(65 + oi)})</strong> ${esc(op)}</button>`;
    }).join("") + (picked != null ? `<div class="clue-highlight" style="font-size:1.15rem;margin-top:12px">✓ ${esc(q.explicacao_pt)}</div>` : "") +
    `<div class="slide-nav"><button type="button" onclick="CASO_UI.stepQuiz(-1)" ${quizRound===0?"disabled":""}>◀ Ronda anterior</button><button type="button" class="btn-primary" onclick="CASO_UI.stepQuiz(1)" ${quizRound>=rondas.length-1?"disabled":""}>Próxima ronda ▶</button></div></div>` : ""}`;
  }

  function render() {
    renderTop();
    const el = document.getElementById("stage-root");
    if (!el) return;
    el.innerHTML = mode === "ensinar" ? renderEnsinar() : mode === "montar" ? renderMontar() : mode === "caso" ? renderCaso() : mode === "ficha" ? renderFicha() : renderEquipas();
  }
  window.addEventListener("keydown", e => { if (e.key === "Escape" && zoomEx != null) CASO_UI.closeZoom(); });
  document.addEventListener("DOMContentLoaded", render);
})();
""".strip()
