"""Motor interativo cliente (JS) 100% agnóstico e offline para o ecrã do professor.

Suporta múltiplas lições (Lição 1..6), 6 modos (Ensinar, Consulta + Mini-Lab,
Montar pessoa, O caso com pistas progressivas 1..5, Ficha com paginação e zoom,
Equipas com turnos, pontuação automática e efeitos sonoros Web Audio).
"""
from __future__ import annotations


def get_screen_js() -> str:
    """Devolve o código JavaScript completo da aplicação de sala de aula."""
    return r"""
(function(){
  const D = window.CASO_APP || {};
  const meta = D.caso_meta || {}, guia = D.guia || {}, consulta = D.consulta || {};
  const pistas = D.pistas || [], suspeitos = D.suspeitos || [], cores = D.cores || {};
  const builder = D.construtor || {}, opcoesB = builder.opcoes || {};
  const licoes = (Array.isArray(D.licoes) && D.licoes.length) ? D.licoes : [D.licao || {}];
  const storageKey = "caso_elim_" + (meta.id || "unid");

  let licIdx = 0, mode = "ensinar", slideIdx = 0, zhOn = false, fxOn = true;
  let zoomEx = null, fichaPage = 0, activeClue = 1, unlockAllClues = false, casoFeedback = "";
  let slideOpen = {}, fichaOpen = {}, labPick = {}, mascotIdx = 0;
  let quizRound = 0, quizPick = {}, teamCount = 2, teamTurn = 0, teamScores = [0, 0, 0, 0], streak = 0;
  let elimSet = new Set();

  try {
    const raw = JSON.parse(localStorage.getItem(storageKey) || "[]");
    if (Array.isArray(raw)) raw.forEach(id => elimSet.add(String(id)));
  } catch(e) {}
  function saveElim() {
    try { localStorage.setItem(storageKey, JSON.stringify(Array.from(elimSet))); } catch(e) {}
  }

  function sfx(kind) {
    if (!fxOn) return;
    try {
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      const ctx = window._casoAC || (window._casoAC = new AC());
      const osc = ctx.createOscillator(), g = ctx.createGain();
      osc.connect(g); g.connect(ctx.destination);
      const t = ctx.currentTime;
      if (kind === "ok") {
        osc.type = "triangle"; osc.frequency.setValueAtTime(523, t); osc.frequency.setValueAtTime(659, t + 0.08); osc.frequency.setValueAtTime(784, t + 0.16);
        g.gain.setValueAtTime(0.14, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.32); osc.start(t); osc.stop(t + 0.33);
      } else if (kind === "bad") {
        osc.type = "sawtooth"; osc.frequency.setValueAtTime(220, t); osc.frequency.setValueAtTime(175, t + 0.1);
        g.gain.setValueAtTime(0.1, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.25); osc.start(t); osc.stop(t + 0.26);
      } else {
        osc.type = "sine"; osc.frequency.setValueAtTime(600, t); osc.frequency.exponentialRampToValueAtTime(840, t + 0.07);
        g.gain.setValueAtTime(0.08, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.1); osc.start(t); osc.stop(t + 0.11);
      }
    } catch(e) {}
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

  const curLic = () => licoes[licIdx] || licoes[0] || {};
  const curSlides = () => {
    const lic = curLic();
    const g = lic.gancho_proxima_licao ? [{
      id: "GANCHO-" + (lic.numero || 1), tipo: "gancho",
      titulo_pt: lic.gancho_proxima_licao.titulo_pt, titulo_zh: lic.gancho_proxima_licao.titulo_zh,
      fala_guia_pt: lic.gancho_proxima_licao.texto_pt, fala_guia_zh: lic.gancho_proxima_licao.texto_zh,
      destaque_pt: lic.gancho_proxima_licao.texto_pt, destaque_zh: lic.gancho_proxima_licao.texto_zh,
      cartoes_revelar: []
    }] : [];
    return (lic.slides_ensinar || []).concat(g);
  };
  const esc = s => String(s == null ? "" : s).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;");
  const audBtn = (txt, label) => txt ? `<button type="button" class="aud-btn" data-speak="${esc(txt)}" onclick="event.stopPropagation();window.playPT(this)">🔊 ${label || "Ouvir"}</button>` : "";
  const mascotLines = [
    guia.saudacao_pt || "Olá! Vamos investigar o caso!",
    "Lê cada pista com atenção — a resposta está no português!",
    "Toca num suspeito no quadro «O caso» para o riscar.",
    "No modo «Ficha», usa «Ampliar» para a última fila ver bem!"
  ];

  function activeStepKey() {
    if (mode === "ficha") return "ficha";
    if (mode === "caso") return "caso";
    if (mode === "ensinar") {
      const sl = curSlides();
      if (slideIdx === 0) return "pista";
      if (sl.length > 1 && slideIdx === sl.length - 1) return "gancho";
      return "ensinar";
    }
    return "";
  }

  window.CASO_UI = {
    setLesson(idx) {
      licIdx = Math.max(0, Math.min(licoes.length - 1, idx));
      slideIdx = 0; slideOpen = {}; fichaOpen = {}; fichaPage = 0; zoomEx = null;
      quizRound = 0; quizPick = {}; casoFeedback = "";
      activeClue = Number(curLic().pista_numero || 1);
      sfx("pop"); render();
    },
    setMode(m) { mode = m; casoFeedback = ""; sfx("pop"); render(); },
    goStep(k) {
      const sl = curSlides();
      if (k === "pista") { mode = "ensinar"; slideIdx = 0; }
      else if (k === "ensinar") { mode = "ensinar"; slideIdx = sl.length > 1 ? 1 : 0; }
      else if (k === "ficha") { mode = "ficha"; }
      else if (k === "caso") { mode = "caso"; }
      else if (k === "gancho") { mode = "ensinar"; slideIdx = Math.max(0, sl.length - 1); }
      sfx("pop"); render();
    },
    toggleZh() { zhOn = !zhOn; document.body.classList.toggle("show-zh", zhOn); sfx("pop"); renderTop(); },
    toggleFx() { fxOn = !fxOn; renderTop(); },
    toggleFull() {
      try { if (!document.fullscreenElement) document.documentElement.requestFullscreen(); else document.exitFullscreen(); } catch(e) {}
    },
    boopMascot() {
      mascotIdx = (mascotIdx + 1) % mascotLines.length;
      sfx("pop"); render();
      const b = document.querySelector(".hero-mascot .aud-btn");
      if (b && window.playPT) window.playPT(b);
    },
    stepSlide(d) { const sl = curSlides(); slideIdx = Math.max(0, Math.min(sl.length - 1, slideIdx + d)); sfx("pop"); render(); },
    togSlideItem(k) { slideOpen[k] = !slideOpen[k]; sfx("pop"); render(); },
    revSlideAll() {
      const s = curSlides()[slideIdx] || {};
      ((s.tabela_conjugacao && s.tabela_conjugacao.linhas) || []).forEach((_, i) => slideOpen[`s${slideIdx}_t${i}`] = true);
      (s.cartoes_revelar || []).forEach((_, i) => slideOpen[`s${slideIdx}_c${i}`] = true);
      sfx("ok"); render();
    },
    setLab(id, idx) { labPick[id] = idx; sfx("pop"); render(); },
    setTrait(k, v) { bState[k] = v; sfx("pop"); render(); },
    randomPerson() {
      const pick = arr => arr[Math.floor(Math.random() * arr.length)];
      Object.keys(opcoesB).forEach(k => { const a = opcoesB[k]; if (Array.isArray(a) && a.length) bState[k] = pick(a).id; });
      if (bState.genero === "f" && Math.random() < 0.85) bState.pelos_faciais = "nenhum";
      sfx("ok"); render();
    },
    setClue(n) {
      const maxUnlocked = unlockAllClues ? pistas.length : Number(curLic().pista_numero || 1);
      if (n <= maxUnlocked) { activeClue = n; casoFeedback = ""; sfx("pop"); render(); }
    },
    togUnlockClues() { unlockAllClues = !unlockAllClues; sfx("pop"); render(); },
    checkCaso() {
      const maxP = unlockAllClues ? activeClue : Number(curLic().pista_numero || 1);
      const expectedOut = new Set();
      pistas.filter(p => Number(p.numero) <= maxP).forEach(p => (p.eliminados_esperados || []).forEach(id => expectedOut.add(String(id))));
      const missing = Array.from(expectedOut).filter(id => !elimSet.has(id));
      const extra = Array.from(elimSet).filter(id => !expectedOut.has(id));
      if (!missing.length && !extra.length) {
        casoFeedback = `✓ Perfeito! Estão riscados exatamente os ${expectedOut.size} suspeitos até à Pista ${maxP} (restam ${suspeitos.length - expectedOut.size}).`;
        sfx("ok");
      } else {
        casoFeedback = `Ainda há ajustes: faltam riscar ${missing.length} suspeito(s) e há ${extra.length} riscado(s) a mais para a Pista ${maxP}.`;
        sfx("bad");
      }
      render();
    },
    togSuspect(id) {
      const k = String(id);
      if (elimSet.has(k)) elimSet.delete(k); else elimSet.add(k);
      casoFeedback = ""; saveElim(); sfx("pop"); render();
    },
    resetCaso() { elimSet.clear(); casoFeedback = ""; saveElim(); sfx("pop"); render(); },
    setFichaPage(p) { fichaPage = p; sfx("pop"); render(); },
    togBlank(id) { fichaOpen[id] = !fichaOpen[id]; sfx("pop"); render(); },
    revExAll(exNum, openState) {
      (curLic().exercicios_ficha || []).filter(e => !exNum || e.numero === exNum).forEach(e => {
        for (let i = 0; i < 12; i++) fichaOpen[`E${e.numero}-${i}`] = openState;
      });
      sfx("ok"); render();
    },
    openZoom(n) { zoomEx = n; sfx("pop"); render(); },
    closeZoom() { zoomEx = null; render(); },
    setTeams(n) { teamCount = n; if (teamTurn >= n) teamTurn = 0; sfx("pop"); render(); },
    setTurn(i) { teamTurn = i; sfx("pop"); render(); },
    addScore(i, d) { teamScores[i] = Math.max(0, teamScores[i] + d); sfx(d > 0 ? "ok" : "pop"); render(); },
    resetScores() { teamScores = [0, 0, 0, 0]; quizPick = {}; streak = 0; teamTurn = 0; sfx("pop"); render(); },
    stepQuiz(d) {
      const r = curLic().rondas_equipas || [];
      quizRound = Math.max(0, Math.min(r.length - 1, quizRound + d)); sfx("pop"); render();
    },
    pickQuiz(oi) {
      if (quizPick[quizRound] != null) return;
      const q = (curLic().rondas_equipas || [])[quizRound] || {};
      quizPick[quizRound] = oi;
      if (oi === q.correta_indice) {
        teamScores[teamTurn] += 10; streak += 1; sfx("ok");
      } else {
        streak = 0; sfx("bad");
      }
      teamTurn = (teamTurn + 1) % teamCount;
      render();
    }
  };

  function renderTop() {
    const btnZh = document.getElementById("btn-zh");
    if (btnZh) { btnZh.className = "zh-toggle" + (zhOn ? " active" : ""); btnZh.textContent = zhOn ? "繁體中文: ON" : "繁體中文: OFF"; }
    const btnFx = document.getElementById("btn-fx");
    if (btnFx) { btnFx.className = "zh-toggle" + (fxOn ? " active" : ""); btnFx.textContent = fxOn ? "🔊 Som" : "🔇 Som"; }
    document.querySelectorAll(".mode-tab").forEach(b => b.classList.toggle("active", b.dataset.mode === mode));
    document.querySelectorAll(".lesson-btn").forEach(b => b.classList.toggle("active", Number(b.dataset.lessonIdx) === licIdx));
    const rib = document.getElementById("step-ribbon");
    if (rib) {
      const etapas = curLic().etapas || [], sk = activeStepKey();
      rib.innerHTML = etapas.map((et, i) => (i > 0 ? '<span class="step-arrow">→</span>' : "") +
        `<button type="button" class="step-pill${et.chave === sk ? " active" : ""}" data-step="${esc(et.chave)}" onclick="CASO_UI.goStep('${esc(et.chave)}')">${esc(et.nome_pt)}<span class="zh">${esc(et.nome_zh)}</span></button>`).join("");
    }
  }

  function renderEnsinar() {
    const sl = curSlides(), s = sl[slideIdx] || {};
    const conj = s.tabela_conjugacao ? `<table class="conj-table"><thead><tr><th>Pronome / Caso</th><th>Forma (${esc(s.tabela_conjugacao.verbo)})</th><th>Exemplo</th></tr></thead><tbody>` +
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
    <div class="slide-nav"><button type="button" onclick="CASO_UI.stepSlide(-1)" ${slideIdx === 0 ? "disabled" : ""}>◀ Anterior</button><span><strong>Ecrã ${slideIdx + 1} de ${sl.length}</strong></span><div style="display:flex;gap:8px"><button type="button" onclick="CASO_UI.setMode('ficha')">Ir para a Ficha</button><button type="button" class="btn-primary" onclick="CASO_UI.stepSlide(1)" ${slideIdx >= sl.length - 1 ? "disabled" : ""}>Seguinte ▶</button></div></div></div>`;
  }

  function renderConsulta() {
    const hero = `<div class="hero-banner"><div><span class="hero-eyebrow">${esc(meta.disciplina)} · ${esc(meta.unidade)}</span><h1>${esc(meta.titulo)} <em>(Lições 1–${licoes.length})</em></h1><p style="margin:6px 0 12px">${esc(meta.contexto_pt)}</p><div class="zh" style="color:#fff3c5">${esc(meta.contexto_zh)}</div><div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px"><button type="button" class="btn-warn" onclick="CASO_UI.setMode('ensinar')">▶ Começar Lição ${curLic().numero || 1}</button><button type="button" onclick="CASO_UI.setMode('caso')">🔎 Abrir quadro do caso</button><button type="button" onclick="CASO_UI.setMode('montar')">🧩 Montar pessoa</button></div></div>
    <div class="hero-mascot" onclick="CASO_UI.boopMascot()">${guia.svg || ""}<div style="font-family:Georgia,serif;font-weight:800;font-size:0.95rem;margin:6px 0">${esc(mascotLines[mascotIdx])}</div>${audBtn(mascotLines[mascotIdx], "Vasco")}</div></div>`;
    const quadros = `<div class="consulta-grid">` + (consulta.quadros_verbos || []).map(q =>
      `<div class="consulta-card"><div class="consulta-head" style="background:${esc(q.cor || "#ffdd61")}">${esc(q.titulo_pt)}<div class="zh">${esc(q.titulo_zh)}</div></div><table class="conj-table" style="margin:0;border:0"><tbody>` +
      (q.linhas || []).map(r => `<tr><td><strong>${esc(r[0])}</strong></td><td><strong>${esc(r[1])}</strong></td><td>${esc(r[2])} ${audBtn(r[2], "")}</td></tr>`).join("") + `</tbody></table></div>`
    ).join("") + `</div>`;
    const labs = (consulta.mini_labs || []).map(lab => {
      const idx = labPick[lab.id] || 0, c = (lab.casos || [])[idx] || {};
      return `<div class="mini-lab"><h3 style="margin:0">${esc(lab.titulo_pt)}</h3><div class="zh">${esc(lab.titulo_zh)}</div><div class="lab-tabs">` +
        (lab.casos || []).map((it, i) => `<button type="button" class="lab-btn${i === idx ? " active" : ""}" onclick="CASO_UI.setLab('${esc(lab.id)}',${i})">${esc(it.label)}</button>`).join("") +
        `</div><div class="lab-result"><div><strong>A:</strong> <span class="agr-chip">${esc(c.ser)}</span> ${audBtn(c.ser, "")}</div><div><strong>B:</strong> <span class="agr-inv">${esc(c.estar)}</span> ${audBtn(c.estar, "")}</div><div style="grid-column:1/-1;border-top:1.5px dashed var(--ink);padding-top:8px"><strong>Regra:</strong> ${esc(c.regra)}<div class="zh">${esc(c.zh)}</div></div></div></div>`;
    }).join("");
    return hero + labs + quadros;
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
    const pMax = unlockAllClues ? pistas.length : Number(curLic().pista_numero || 1);
    const showP = Math.min(activeClue, pMax);
    const pista = pistas.find(p => Number(p.numero) === showP) || pistas[0] || {};
    const restam = suspeitos.length - elimSet.size;
    const tabs = `<div class="clue-tabs">` + pistas.map(p => {
      const n = Number(p.numero), locked = n > pMax;
      return `<button type="button" class="clue-tab${n === showP ? " active" : ""}${locked ? " locked" : ""}" onclick="CASO_UI.setClue(${n})">${locked ? "🔒 " : ""}Pista ${n}</button>`;
    }).join("") + `<button type="button" class="clue-tab" onclick="CASO_UI.togUnlockClues()">${unlockAllClues ? "🔓 Todas abertas" : "🔑 Abrir todas (prof.)"}</button></div>`;
    const solved = (restam === 1 && !elimSet.has(String(meta.culpado_id))) ? `<div class="solved-banner">🎉 Caso resolvido! ${esc(meta.desfecho_licao6_pt)}<div class="zh">${esc(meta.desfecho_licao6_zh)}</div></div>` : "";
    return `${solved}<div class="clue-banner"><div style="flex:1">${tabs}<strong>${esc(pista.titulo_pt)}</strong> — ${esc(pista.fonte_pt)}<div style="font-size:1.25rem;font-weight:800;color:var(--purple);margin-top:4px">${esc(pista.texto_pt)} ${audBtn(pista.texto_pt, "Ouvir pista")}</div><div class="zh">${esc(pista.titulo_zh)} · ${esc(pista.texto_zh)}</div>${casoFeedback ? `<div style="margin-top:8px;font-weight:800;color:var(--ok)">${esc(casoFeedback)}</div>` : ""}</div>
    <div style="text-align:right;display:flex;flex-direction:column;gap:8px"><div style="font-size:1.22rem;font-weight:800">Ficam: <span style="color:var(--ok)">${restam}</span> / ${suspeitos.length}</div><button type="button" class="btn-ok" onclick="CASO_UI.checkCaso()">✓ Verificar Pista ${showP}</button><button type="button" id="btn-reset-caso" class="btn-warn" onclick="CASO_UI.resetCaso()">↺ Repor quadro</button></div></div>
    <div class="suspect-grid">` + suspeitos.map(s => {
      const out = elimSet.has(String(s.id));
      let lines = "";
      for (let k = 1; k <= pMax; k++) {
        const pt = (s.linhas_cartao && (s.linhas_cartao[k] || s.linhas_cartao[String(k)])) || "";
        const zh = (s.linhas_cartao_zh && (s.linhas_cartao_zh[k] || s.linhas_cartao_zh[String(k)])) || "";
        if (pt) lines += `<div class="suspect-line"><strong>L${k}:</strong> ${esc(pt)} ${audBtn(pt, "")}<div class="zh">${esc(zh)}</div></div>`;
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
    const lic = curLic(), cab = lic.cabecalho_ficha || {}, exs = lic.exercicios_ficha || [];
    const shown = fichaPage === 0 ? exs : exs.filter(e => Number(e.pagina_sugerida || 1) === fichaPage);
    const anyOpen = Object.values(fichaOpen).some(Boolean);
    const zEx = exs.find(e => e.numero === zoomEx);
    const licN = lic.numero || 1;
    const modal = zEx ? `<div id="zoom-modal" class="zoom-backdrop open" onclick="if(event.target===this)CASO_UI.closeZoom()"><div class="zoom-dialog"><div class="ficha-ex-head"><h2 style="margin:0">${zEx.numero}. ${esc(zEx.titulo_pt)}</h2><div style="display:flex;gap:8px"><button type="button" class="btn-warn" onclick="CASO_UI.revExAll(${zEx.numero},true)">Revelar exercício</button><button type="button" class="btn-primary" id="btn-close-zoom" onclick="CASO_UI.closeZoom()">✕ Fechar ampliação</button></div></div><p><em>${esc(zEx.instrucao_pt)}</em></p><div class="zh">${esc(zEx.instrucao_zh)}</div>${renderExBody(zEx)}</div></div>` : `<div id="zoom-modal" class="zoom-backdrop"></div>`;
    return `<div class="ficha-toolbar"><div style="display:flex;gap:6px;flex-wrap:wrap;align-items:center"><strong>Páginas:</strong>` +
      [0,1,2].map(p => `<button type="button" class="${fichaPage===p?"btn-primary":""}" onclick="CASO_UI.setFichaPage(${p})">${p===0?"Todas":"Pág. "+p}</button>`).join("") +
      `<strong style="margin-left:8px">🔍 Ampliar:</strong>` + exs.map(e => `<button type="button" data-zoom-ex="${e.numero}" onclick="CASO_UI.openZoom(${e.numero})">Ex. ${e.numero}</button>`).join("") +
      `</div><div style="display:flex;gap:8px;flex-wrap:wrap"><a class="aud-btn" style="text-decoration:none" href="output/ficha-licao${licN}-aluno.pdf" target="_blank">📄 PDF Aluno</a><a class="aud-btn" style="text-decoration:none" href="output/ficha-licao${licN}-solucoes.pdf" target="_blank">🗝️ PDF Soluções</a><button type="button" id="btn-ficha-reveal-all" class="btn-ok" onclick="CASO_UI.revExAll(0,${!anyOpen})">${anyOpen ? "Esconder todas" : "Revelar tudo"}</button></div></div>
    <div class="ficha-sheet"><div class="ficha-header"><div style="font-weight:800">${esc(cab.escola)}</div><div style="font-size:1.15rem;font-weight:800;margin:4px 0">${esc(cab.titulo_documento)}</div></div>` +
    shown.map(e => `<section class="ficha-ex" data-ex-num="${e.numero}"><div class="ficha-ex-head"><h3 style="margin:0">${e.numero}. ${esc(e.titulo_pt)} <span class="zh">${esc(e.titulo_zh)}</span></h3><button type="button" class="btn-warn" onclick="CASO_UI.openZoom(${e.numero})">🔍 Ampliar exercício</button></div><p style="margin:4px 0 10px;color:var(--muted)">${esc(e.instrucao_pt)}<span class="zh">${esc(e.instrucao_zh)}</span></p>${renderExBody(e)}</section>`).join("") + `</div>${modal}`;
  }

  function renderEquipas() {
    const rondas = curLic().rondas_equipas || [], q = rondas[quizRound] || {}, picked = quizPick[quizRound];
    const pct = rondas.length ? Math.round(((quizRound + 1) / rondas.length) * 100) : 0;
    let cards = "";
    for (let i = 0; i < teamCount; i++) {
      const turn = i === teamTurn;
      cards += `<div class="team-card${turn ? " is-turn" : ""}" onclick="CASO_UI.setTurn(${i})" style="cursor:pointer">${turn ? '<span class="team-turn-pill">★ VEZ DESTA EQUIPA</span><br>' : ""}<strong>Equipa ${i + 1}</strong><div class="team-score">${teamScores[i]}</div><div style="display:flex;gap:8px;justify-content:center" onclick="event.stopPropagation()"><button type="button" onclick="CASO_UI.addScore(${i},-5)">−5</button><button type="button" class="btn-primary" onclick="CASO_UI.addScore(${i},10)">+10</button></div></div>`;
    }
    return `<div class="ficha-toolbar"><div style="display:flex;gap:6px;align-items:center;flex-wrap:wrap"><strong>Equipas:</strong>` + [1,2,3,4].map(n => `<button type="button" class="${teamCount===n?"btn-primary":""}" onclick="CASO_UI.setTeams(${n})">${n}</button>`).join("") + `<span class="aud-btn" style="background:var(--yellow)">🔥 Série: ${streak}</span></div><button type="button" class="btn-warn" onclick="CASO_UI.resetScores()">↺ Repor jogo</button></div>
    <div class="teams-grid">${cards}</div>
    <div class="quiz-progress"><i style="width:${pct}%"></i></div>
    ${q.pergunta_pt ? `<div class="slide-card"><div class="slide-head"><div><span class="suspect-num">${esc(q.categoria_pt)}</span><span class="zh">${esc(q.categoria_zh)}</span><h3 style="font-size:1.45rem;margin:8px 0">${esc(q.pergunta_pt)} ${audBtn(q.pergunta_pt, "Ouvir")}</h3><div class="zh">${esc(q.pergunta_zh)}</div></div><span><strong>Ronda ${quizRound + 1} / ${rondas.length}</strong></span></div>` +
    (q.opcoes || []).map((op, oi) => {
      const cls = picked == null ? "" : (oi === q.correta_indice ? " correct" : (oi === picked ? " wrong" : ""));
      return `<button type="button" class="quiz-opt${cls}" onclick="CASO_UI.pickQuiz(${oi})"><strong>${String.fromCharCode(65 + oi)})</strong> ${esc(op)}</button>`;
    }).join("") + (picked != null ? `<div class="clue-highlight" style="font-size:1.15rem;margin-top:12px">${picked === q.correta_indice ? "✓ +10 pontos! " : "✗ "}${esc(q.explicacao_pt)}</div>` : "") +
    `<div class="slide-nav"><button type="button" onclick="CASO_UI.stepQuiz(-1)" ${quizRound===0?"disabled":""}>◀ Ronda anterior</button><button type="button" class="btn-primary" onclick="CASO_UI.stepQuiz(1)" ${quizRound>=rondas.length-1?"disabled":""}>Próxima ronda ▶</button></div></div>` : ""}`;
  }

  function render() {
    renderTop();
    const el = document.getElementById("stage-root");
    if (!el) return;
    el.innerHTML = mode === "ensinar" ? renderEnsinar()
      : mode === "consulta" ? renderConsulta()
      : mode === "montar" ? renderMontar()
      : mode === "caso" ? renderCaso()
      : mode === "ficha" ? renderFicha()
      : renderEquipas();
  }
  window.addEventListener("keydown", e => { if (e.key === "Escape" && zoomEx != null) CASO_UI.closeZoom(); });
  document.addEventListener("DOMContentLoaded", render);
})();
""".strip()
