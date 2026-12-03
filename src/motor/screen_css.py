"""Folha de estilos editorial de alto contraste para projeção em sala (1280x800 e 1920x1080).

Inspirada no estilo SG1 (papel creme pontilhado, contornos a tinta escura, sombras
sólidas e cartões táteis) e na ficha A4 P&B de SG3. 100% independente de conteúdo
fixo de unidade; apoio em chinês tradicional desligado por predefinição.
"""
from __future__ import annotations


def get_screen_css() -> str:
    """Devolve o CSS completo para incorporar no ficheiro HTML standalone."""
    return """
:root {
  --bg: #fff8e9;
  --surface: #fffdf6;
  --surface-alt: #f7f2ff;
  --ink: #26213e;
  --navy: #30224f;
  --purple: #563eb1;
  --muted: #4f4369;
  --border: #26213e;
  --yellow: #ffdd61;
  --green: #bbec80;
  --sky: #88dad9;
  --pink: #ffa8c0;
  --peach: #ffc8a2;
  --ok: #2b6b2f;
  --ok-soft: #d7f3c8;
  --danger: #a83c2b;
  --danger-soft: #ffe0d8;
  --radius: 14px;
  --shadow: 3px 4px 0 #26213e;
  --shadow-lg: 5px 6px 0 #26213e;
}
*, *::before, *::after { box-sizing: border-box; }
html, body {
  margin: 0; padding: 0;
  background-color: var(--bg);
  background-image: radial-gradient(#e1cfa9 0.9px, transparent 1px);
  background-size: 9px 9px;
  color: var(--ink);
  font-family: "Avenir Next", "Helvetica Neue", Arial, "PingFang HK", "PingFang TC", sans-serif;
  font-size: 19px; line-height: 1.45;
  -webkit-font-smoothing: antialiased;
}
button {
  font: inherit; cursor: pointer; border-radius: 10px;
  border: 2px solid var(--ink); background: var(--surface); color: var(--ink);
  padding: 8px 15px; font-weight: 700; box-shadow: 2px 2px 0 var(--ink);
  transition: transform 0.12s ease, box-shadow 0.12s ease, background 0.14s ease;
  touch-action: manipulation;
}
button:hover:not(:disabled) { transform: translate(-1px, -1px); box-shadow: 3px 3px 0 var(--ink); background: #fff9dc; }
button:active:not(:disabled) { transform: translate(1px, 1px); box-shadow: 1px 1px 0 var(--ink); }
button:focus-visible { outline: 3px solid #1978a8; outline-offset: 3px; }
button:disabled { opacity: 0.45; cursor: default; box-shadow: none; }
button.btn-primary { background: var(--purple); border-color: var(--ink); color: #fffaf0; box-shadow: 3px 3px 0 var(--ink); }
button.btn-primary:hover:not(:disabled) { background: #432d94; color: #fff; }
button.btn-ok { background: var(--green); border-color: var(--ink); color: var(--ink); }
button.btn-warn { background: var(--yellow); border-color: var(--ink); color: var(--ink); }
.aud-btn {
  display: inline-flex; align-items: center; gap: 6px;
  padding: 5px 12px; font-size: 0.88rem; border-radius: 999px;
  background: #ffffff; border: 2px solid var(--ink); color: var(--ink);
  box-shadow: 2px 2px 0 var(--ink);
}
.aud-btn.is-speaking { background: var(--yellow); }

/* Apoio em Chinês Tradicional: SEMPRE escondido por predefinição */
.zh { display: none !important; color: var(--muted); font-weight: 500; }
body.show-zh div.zh, body.show-zh p.zh { display: block !important; margin-top: 4px; font-size: 0.9em; }
body.show-zh span.zh { display: inline !important; margin-left: 6px; font-size: 0.88em; }

/* Barra superior editorial (estilo SG1) + fita das 5 etapas */
.topbar {
  position: sticky; top: 0; z-index: 40;
  display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap;
  background: radial-gradient(circle at 82% 20%, #6e54cf 0%, #563eb1 58%, #3a2682 100%);
  color: #fff9e9; padding: 11px 22px;
  border-bottom: 3px solid var(--ink); box-shadow: 0 4px 0 rgba(38, 33, 62, 0.16);
}
.brand-title {
  font-family: Georgia, "Iowan Old Style", serif;
  font-size: 1.24rem; font-weight: 800; letter-spacing: -0.02em; color: #fffaf0;
}
.brand-sub { font-size: 0.86rem; color: #ffdd61; font-weight: 650; }
.mode-tabs { display: flex; gap: 7px; flex-wrap: wrap; }
.mode-tab {
  background: #fffdf5; color: var(--ink); border: 2px solid var(--ink);
  padding: 7px 14px; font-size: 0.94rem; border-radius: 999px; box-shadow: 2px 2px 0 var(--ink);
}
.mode-tab:hover:not(:disabled) { background: #fff3c5; }
.mode-tab.active { background: var(--yellow); color: var(--ink); box-shadow: 3px 3px 0 var(--ink); }
.top-actions { display: flex; align-items: center; gap: 8px; }
.zh-toggle { background: #fffdf5; color: var(--ink); border: 2px solid var(--ink); font-size: 0.9rem; border-radius: 999px; }
.zh-toggle.active { background: var(--yellow); color: var(--ink); }

.step-ribbon {
  display: flex; align-items: center; justify-content: center; gap: 8px; flex-wrap: wrap;
  background: #f4ead2; border-bottom: 2px solid var(--ink); padding: 7px 16px;
}
.lesson-bar-wrap {
  background: #fffdf6; border-bottom: 2px solid var(--ink); padding: 7px 16px;
}
.lesson-bar {
  max-width: 1520px; margin: 0 auto; display: flex; gap: 7px; flex-wrap: wrap; justify-content: center;
}
.lesson-btn {
  padding: 5px 13px; font-size: 0.88rem; border-radius: 10px; background: #fff;
  border: 2px solid var(--ink); box-shadow: 2px 2px 0 var(--ink);
}
.lesson-btn.active { background: var(--purple); color: #fffaf0; }
.hero-banner {
  background: radial-gradient(circle at 82% 20%, #6e54cf 0%, #563eb1 58%, #3a2682 100%);
  color: #fff9e9; border: 2.5px solid var(--ink); border-radius: 20px; box-shadow: var(--shadow-lg);
  padding: 20px 26px; margin-bottom: 18px; display: grid; grid-template-columns: 1.4fr auto; gap: 18px; align-items: center;
}
.hero-eyebrow {
  display: inline-block; background: var(--yellow); color: var(--ink); border: 2px solid var(--ink);
  padding: 2px 11px; font-family: "Courier New", monospace; font-weight: 800; font-size: 0.86rem; transform: rotate(-1deg);
}
.hero-banner h1 { font-family: Georgia, serif; font-size: clamp(1.7rem, 2.6vw, 2.3rem); margin: 8px 0 6px; line-height: 1.08; }
.hero-banner h1 em { color: var(--yellow); font-style: italic; }
.hero-mascot {
  background: #fffdf6; border: 2.5px solid var(--ink); border-radius: 16px; box-shadow: 4px 4px 0 var(--ink);
  padding: 10px 14px; text-align: center; cursor: pointer; color: var(--ink); min-width: 190px;
}
.hero-mascot:hover { transform: scale(1.03) rotate(-1deg); }
.consulta-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; margin-bottom: 20px; }
.consulta-card { background: #fffdf6; border: 2px solid var(--ink); border-radius: 15px; box-shadow: var(--shadow); overflow: hidden; }
.consulta-head { padding: 11px 16px; border-bottom: 2px solid var(--ink); font-weight: 800; font-size: 1.08rem; }
.mini-lab { background: #fff7dc; border: 2px solid var(--ink); border-radius: 16px; box-shadow: var(--shadow); padding: 16px 20px; margin-bottom: 16px; }
.lab-tabs { display: flex; gap: 8px; flex-wrap: wrap; margin: 10px 0 12px; }
.lab-btn { border-radius: 9px; padding: 6px 13px; font-size: 0.94rem; }
.lab-btn.active { background: var(--navy); color: #fff; }
.lab-result { background: #fff; border: 2px solid var(--ink); border-radius: 12px; padding: 14px 18px; display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.clue-tabs { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 10px; }
.clue-tab { padding: 5px 12px; font-size: 0.88rem; border-radius: 999px; }
.clue-tab.active { background: var(--navy); color: var(--yellow); }
.clue-tab.locked { opacity: 0.45; }
.solved-banner {
  background: var(--green); border: 2.5px solid var(--ink); border-radius: 16px; box-shadow: var(--shadow);
  padding: 16px 22px; margin-bottom: 16px; font-size: 1.15rem; font-weight: 700;
}
.team-card.is-turn { outline: 4px solid var(--yellow); transform: translateY(-4px); box-shadow: 6px 7px 0 var(--ink); }
.team-turn-pill { display: inline-block; background: var(--navy); color: var(--yellow); font-size: 0.78rem; padding: 2px 9px; border-radius: 999px; margin-bottom: 4px; }
.quiz-progress { height: 12px; background: #fff; border: 2px solid var(--ink); border-radius: 999px; overflow: hidden; margin-bottom: 14px; }
.quiz-progress i { display: block; height: 100%; background: linear-gradient(90deg, #563eb1, #ff7a6b, #ffdd61); transition: width 0.25s ease; }
@media (max-width: 960px) { .consulta-grid, .lab-result, .hero-banner { grid-template-columns: 1fr; } }
.step-pill {
  background: #fffdf6; border: 2px solid var(--ink); color: var(--ink);
  padding: 5px 14px; border-radius: 999px; font-size: 0.9rem; font-weight: 750;
  box-shadow: 2px 2px 0 var(--ink);
}
.step-pill.active { background: var(--navy); border-color: var(--ink); color: var(--yellow); }
.step-arrow { color: var(--ink); font-weight: 900; user-select: none; }

/* Contentor principal + barra do guia em estilo banda desenhada */
.stage { max-width: 1520px; margin: 0 auto; padding: 18px 24px 40px; }
.guide-bar {
  display: flex; align-items: center; gap: 16px;
  background-color: #d8f5f0;
  background-image: radial-gradient(rgba(38, 33, 62, 0.1) 1px, transparent 1.2px);
  background-size: 8px 8px;
  border: 2px solid var(--ink); border-radius: 16px; box-shadow: var(--shadow);
  padding: 12px 18px; margin-bottom: 16px;
}
.guide-svg { flex-shrink: 0; }
.guide-speech {
  flex: 1; background: #fffdf6; border: 2px solid var(--ink); border-radius: 14px;
  padding: 10px 16px; font-family: Georgia, serif; font-size: 1.18rem; font-weight: 700; color: var(--ink);
  position: relative;
}
.guide-speech::before {
  content: ""; position: absolute; left: -10px; top: 18px; width: 14px; height: 14px;
  background: #fffdf6; border-left: 2px solid var(--ink); border-bottom: 2px solid var(--ink);
  transform: rotate(45deg);
}

/* Modo 1: Ensinar */
.slide-card {
  background: var(--surface); border: 2px solid var(--ink); border-radius: 18px;
  padding: 24px 30px; box-shadow: var(--shadow-lg);
}
.slide-head { display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; margin-bottom: 14px; }
.slide-title {
  font-family: Georgia, "Iowan Old Style", serif;
  font-size: 1.85rem; font-weight: 700; letter-spacing: -0.025em; margin: 0; color: var(--ink);
}
.clue-highlight {
  background: #fff4ce; border: 2px solid var(--ink); border-left: 8px solid var(--purple);
  border-radius: 14px; box-shadow: 3px 3px 0 var(--ink);
  padding: 16px 20px; font-family: Georgia, serif; font-size: 1.45rem; font-weight: 700; margin: 14px 0;
}
.conj-table { width: 100%; border-collapse: collapse; margin: 14px 0 18px; font-size: 1.18rem; border: 2px solid var(--ink); }
.conj-table th, .conj-table td { border: 1.8px solid var(--ink); padding: 10px 14px; text-align: left; }
.conj-table th { background: var(--yellow); font-weight: 800; }
.conj-table tr:nth-child(even) td { background: #fcf9ef; }
.conj-verb {
  display: inline-block; min-width: 112px; padding: 4px 12px; border-radius: 8px;
  background: #ece4ff; color: transparent; border: 2px dashed var(--purple); cursor: pointer; font-weight: 800;
  user-select: none; text-align: center;
}
.conj-verb.is-open { color: var(--ink); border-style: solid; border-color: var(--ink); background: var(--green); }
.rev-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); gap: 14px; margin-top: 14px; }
.rev-card {
  background: #ffffff; border: 2px solid var(--ink); border-radius: 14px; box-shadow: 3px 3px 0 var(--ink);
  padding: 16px 18px; cursor: pointer; transition: transform 0.14s ease, background 0.14s ease;
}
.rev-card:hover { transform: translateY(-2px); background: #fffdf2; }
.rev-card.is-open { background: #f3ecff; }
.rev-front { font-size: 1.28rem; font-weight: 800; display: flex; justify-content: space-between; align-items: center; gap: 8px; }
.rev-hint { font-size: 0.84rem; color: var(--purple); font-weight: 800; background: var(--yellow); padding: 2px 9px; border-radius: 999px; border: 1.5px solid var(--ink); }
.rev-back { display: none; margin-top: 10px; padding-top: 10px; border-top: 2px dashed var(--ink); font-size: 1.18rem; font-weight: 650; color: var(--navy); }
.rev-card.is-open .rev-back { display: block; }
.slide-nav { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-top: 20px; flex-wrap: wrap; }

/* Modo 2: Montar uma pessoa (inspirado no Passaporte SG1) */
.builder-layout { display: grid; grid-template-columns: 310px 1fr; gap: 22px; align-items: start; }
.builder-stage {
  background: linear-gradient(155deg, #4f35a8 0%, #2d1b69 100%);
  border: 3px solid var(--ink); border-radius: 20px; box-shadow: var(--shadow-lg);
  padding: 18px; text-align: center; position: sticky; top: 80px;
}
.builder-svg {
  width: 100%; max-width: 245px; height: auto; display: block; margin: 0 auto 12px;
  background: radial-gradient(circle at 50% 35%, #fff9de, #ffe799);
  border: 2px solid var(--ink); border-radius: 14px; padding: 6px;
}
.live-sentences {
  background: #fffdf6;
  background-image: repeating-linear-gradient(0deg, transparent, transparent 31px, rgba(207, 197, 173, 0.35) 32px);
  border: 2.5px solid var(--ink); border-radius: 16px; box-shadow: var(--shadow);
  padding: 16px 20px; margin-bottom: 14px; font-family: Georgia, serif; font-size: 1.26rem; font-weight: 700;
}
.agr-chip { background: var(--yellow); color: var(--ink); padding: 1px 8px; border-radius: 7px; border: 1.5px solid var(--ink); font-family: "Avenir Next", Arial, sans-serif; }
.agr-inv { background: var(--pink); color: var(--ink); padding: 1px 8px; border-radius: 7px; border: 1.5px solid var(--ink); font-family: "Avenir Next", Arial, sans-serif; }
.opt-groups { display: grid; grid-template-columns: repeat(auto-fit, minmax(275px, 1fr)); gap: 11px; }
.opt-box { background: #ffffff; border: 2px solid var(--ink); border-radius: 13px; padding: 10px 12px; box-shadow: 2px 3px 0 var(--ink); }
.opt-box:nth-child(3n+1) { background: #f4fce8; }
.opt-box:nth-child(3n+2) { background: #eefafa; }
.opt-box:nth-child(3n) { background: #fff2f6; }
.opt-label { font-size: 0.84rem; font-weight: 850; text-transform: uppercase; letter-spacing: 0.04em; color: var(--navy); margin-bottom: 7px; }
.pill-row { display: flex; flex-wrap: wrap; gap: 6px; }
.pill-btn { padding: 6px 12px; font-size: 0.94rem; border-radius: 999px; display: inline-flex; align-items: center; gap: 6px; background: #ffffff; box-shadow: none; }
.pill-btn.active { background: var(--yellow); border-color: var(--ink); color: var(--ink); box-shadow: 2px 2px 0 var(--ink); }
.swatch { width: 16px; height: 16px; border-radius: 50%; border: 1.5px solid var(--ink); display: inline-block; }

/* Modo 3: O Caso (12 suspeitos) */
.clue-banner {
  background: #fff9dc; border: 2.5px solid var(--ink); border-radius: 16px; box-shadow: var(--shadow);
  padding: 15px 20px; margin-bottom: 18px; display: flex; justify-content: space-between; align-items: center; gap: 16px; flex-wrap: wrap;
}
.suspect-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px; }
.suspect-card {
  position: relative; background: var(--surface); border: 2px solid var(--ink); border-radius: 14px;
  padding: 12px; cursor: pointer; display: flex; flex-direction: column; gap: 8px; box-shadow: var(--shadow);
  transition: transform 0.14s ease, box-shadow 0.14s ease;
}
.suspect-card:hover { transform: translateY(-3px); box-shadow: 5px 7px 0 var(--ink); }
.suspect-top { display: flex; align-items: center; gap: 10px; }
.suspect-top .avatar-svg { width: 78px; height: 78px; flex-shrink: 0; border: 2px solid var(--ink); border-radius: 10px; background: #fffdf6; }
.suspect-num { background: var(--navy); color: var(--yellow); font-family: "Courier New", monospace; font-weight: 800; padding: 2px 8px; border-radius: 6px; font-size: 0.86rem; display: inline-block; }
.suspect-name { font-family: Georgia, serif; font-size: 1.24rem; font-weight: 800; margin-top: 2px; }
.suspect-line { font-size: 0.96rem; color: var(--ink); background: #fff; padding: 8px 10px; border-radius: 9px; border: 1.5px solid #cbc2ad; }
.suspect-card.is-eliminated {
  filter: grayscale(1); opacity: 0.48; background: #e8e5dd; border-style: dashed; box-shadow: none;
}
.suspect-card.is-eliminated:hover { transform: none; box-shadow: none; }
.suspect-card.is-eliminated .suspect-name { text-decoration: line-through; }
.elim-stamp {
  display: none; position: absolute; top: 10px; right: 10px; transform: rotate(-6deg);
  background: #fff; color: #b6364f; border: 2.5px double #b6364f;
  font-family: "Courier New", monospace; font-size: 0.8rem; font-weight: 900; padding: 2px 8px; border-radius: 6px;
}
.suspect-card.is-eliminated .elim-stamp { display: inline-block; }

/* Modo 4: Ficha A4 (estilo SG1/SG3) + Modal de Zoom */
.ficha-toolbar { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 16px; }
.ficha-sheet {
  background: #ffffff; border: 2px solid var(--ink); border-radius: 6px;
  max-width: 1040px; margin: 0 auto; padding: 28px 34px; box-shadow: var(--shadow-lg);
  color: #111;
}
.ficha-header {
  text-align: center; border: 3px solid #111; padding: 10px 14px; margin-bottom: 20px;
  box-shadow: inset 0 0 0 3px #fff, inset 0 0 0 4.5px #111;
}
.ficha-ex { border: 1.8px solid #111; border-radius: 10px; padding: 16px 20px; margin-bottom: 16px; background: #fff; }
.ficha-ex-head { display: flex; justify-content: space-between; align-items: center; gap: 10px; flex-wrap: wrap; margin-bottom: 10px; border-bottom: 1.5px solid #111; padding-bottom: 6px; }
.ficha-blank {
  display: inline-block; min-width: 108px; padding: 2px 12px; margin: 0 4px;
  border: 2px dashed var(--ink); background: #fff4ce; color: transparent;
  border-radius: 8px; font-weight: 800; cursor: pointer; user-select: none; text-align: center;
}
.ficha-blank.is-open { color: #173d19; background: var(--ok-soft); border: 2px solid var(--ok); }
.word-bank { display: flex; flex-wrap: wrap; gap: 10px; padding: 10px 14px; background: #fffdf6; border: 2px dashed #111; border-radius: 10px; margin-bottom: 12px; font-weight: 750; }
.draw-grid { display: grid; grid-template-columns: 1fr 215px; gap: 18px; align-items: center; }
.draw-frame { text-align: center; border: 2px dashed #111; border-radius: 12px; padding: 10px; background: #fffdf6; }
.draw-frame .avatar-svg { width: 168px; height: 168px; }

.zoom-backdrop {
  display: none; position: fixed; inset: 0; z-index: 90;
  background: rgba(38, 33, 62, 0.84); padding: 24px; overflow-y: auto;
}
.zoom-backdrop.open { display: flex; align-items: flex-start; justify-content: center; }
.zoom-dialog {
  background: #fffdf6; border: 3px solid var(--ink); border-radius: 20px; width: 100%; max-width: 1280px;
  padding: 28px 36px; font-size: 1.44rem; box-shadow: 8px 10px 0 var(--ink);
}
.zoom-dialog .ficha-blank { min-width: 150px; font-size: 1.35rem; padding: 4px 16px; }

/* Modo 5: Equipas (estilo SG1) */
.teams-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 14px; margin-bottom: 18px; }
.team-card { background: #ece4ff; border: 2px solid var(--ink); border-radius: 14px; box-shadow: var(--shadow); padding: 14px; text-align: center; }
.team-card:nth-child(1) { background: #a8e5d9; }
.team-card:nth-child(2) { background: #ffdca0; }
.team-card:nth-child(3) { background: #ffc9de; }
.team-card:nth-child(4) { background: #dfd0ff; }
.team-score { font-size: 2.7rem; font-weight: 900; color: var(--ink); margin: 6px 0; }
.quiz-opt { display: block; width: 100%; text-align: left; padding: 14px 18px; margin-top: 10px; font-size: 1.22rem; background: #fff; }
.quiz-opt.correct { background: var(--ok-soft); border-color: var(--ok); color: #173d19; box-shadow: 3px 3px 0 var(--ok); }
.quiz-opt.wrong { background: var(--danger-soft); border-color: var(--danger); color: #5a1d14; }

@media (max-width: 1180px) {
  .suspect-grid { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .builder-layout { grid-template-columns: 265px 1fr; }
}
""".strip()
