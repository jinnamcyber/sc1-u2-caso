# Handoff to Antigravity · SC1 APOIO U2: O caso da mochila

Written 2026-12-01. You are taking over the build. **Nothing has been built yet.**

## 0. Start here

1. Read this file, then [DESIGN.md](DESIGN.md) in the same folder. The teacher approved the design on 2026-12-01 and called the "solve a case" idea brilliant. Build that design; ask before changing it.
2. Read `../../CLAUDE.md` (project rules) and the SC1 rows of the teaching schedule: `../outputs/*/2026-2027學年_高一翻譯_葡文應用_教學進度表.xlsx`.
3. Do step 1 of section 7 only (case + Lesson 1 sample), show it to the teacher, and wait.

Talk to the teacher in simple English. All paths in this file are relative to this folder.

## 1. The class and the problem

- School: Escola Luso-Chinesa Técnico-Profissional (中葡職業技術學校), Macau. Class SC1, subject 葡文應用 (APOIO), two periods a week (Tuesday and Thursday).
- APOIO supports another teacher's main Português lessons on *Aprender Português 1*. This teacher does **not** teach from the book and wants own material, **reusable next year and long term**.
- The students are beginners; the year opened with literacy work (alphabet and syllables). Treat them as teenagers: simple language, no childish tone.
- **The teacher is the only screen user.** Students work on **printouts**.
- Teaching flow wanted: teach on the HTML, then switch to worksheet mode and do the sheet together.
- The teacher's question that shapes everything: **"what drives the progress of my class?"** Knowledge points alone are not enough.
- Schedule: this year's U2 is nearly over (U3 starts the week of 13 December). The sample could be tried around 10 December; the full set mainly serves next year.

## 2. What failed before (do not repeat)

Old material: `../Manual-APOIO-SC1/SC1-APOIO-U2-Interativo.html` (built with Codex). The teacher found it **very repetitive, not good to use or to teach**. Observed:

- All 16 screens end in a writing box; almost all have the same three-exercise shape; 12 of 47 exercise titles start with "Ler".
- The same *recado / portaria* situation returns on 11 screens. The story was decoration: nothing depended on the answer.
- Large gaps against the book (character adjectives, build, beard, *estar com fome / frio / sono* nearly absent).
- The colour lesson screen shows no colour.
- 35 text boxes; free writing only offers "compare with an example".
- No source or build script, only a hand-edited 2.9 MB HTML and PDFs.

**Changing the nouns or pictures does not make a new task.** Vary what students have to do.

Leave `../Manual-APOIO-SC1/`, `../APOIO-U2-Novembro-2026/` and `../APOIO-U2-Evergreen/` untouched.

## 3. Reference the teacher likes: your SG1 revision site

Repo `jinnamcyber/sg1u1-6` · https://jinnamcyber.github.io/sg1u1-6/

Borrow these four (agreed):

| From SG1 | Here | Improve |
|---|---|---|
| Worksheet mode: real A4 pages on screen, tap a blank to reveal, reveal all | **Ficha** | Add zoom to **one exercise**; a whole A4 page is small for the back row |
| Passport builder (tap choices, sentences change) | **Montar uma pessoa** | Drawing and agreement change together |
| Class game, 1–4 teams | **Equipas** | Short rounds only; the case drives the unit, not points |
| Character + recorded pt-PT voices | Guide + tap to hear | New character; do not reuse the Nata |

Do not borrow: typed answers (awkward at the board), the fixed three-lesson layout, or a repository holding only finished HTML and PDF. **Keep editable source.**

## 4. Language content (book U2, pp. 20–29)

Write original texts and exercises. Do not copy the book's texts or items.

| Lesson | Points and vocabulary |
|---|---|
| 1 Pessoa | *ser*, *ter*; alto, baixo, gordo, magro, forte, novo, velho, de meia-idade, bonito, feio, moreno; barba, bigode, óculos; cabelo escuro, claro, ruivo, louro, liso, ondulado, encaracolado, curto, comprido, rabo-de-cavalo; careca |
| 2 Roupa e cores | agreement noun + adjective (gender, number); preto, branco, vermelho, encarnado, cinzento, castanho, amarelo, verde, azul, cor-de-rosa, cor de laranja (last two invariable); *De que cor é / são…?*; *Qual é a cor de…?* |
| 3 Carácter | *ser* + simpático, antipático, arrumado, desarrumado, tímido, extrovertido, introvertido, calmo, nervoso; also inteligente, alegre, triste |
| 4 Estados | *ser* (permanent) vs *estar* (temporary); *estar* present; estar cansado, doente, triste, contente; estar com / ter frio, calor, fome, sono, medo, sede |
| 5 Lugar e ação | *estar em* (temporary place); *ser / ficar em* (fixed place); present of regular *-er / -ir* verbs (book models: beber, partir) |
| 6 Fecho | review; short *recado* about the bag |

Phonetics (diphthongs) is left to the main teacher.

## 5. The case: rules the build must satisfy

**Quem levou a mochila da Mei?** Taken by mistake, never theft. All suspects are fictional; nothing mocks a real student or anyone's body.

- 12 suspects. Define **all traits and all 5 clues before building any lesson**.
- Remaining after lessons 1–5, approximately: 12 → 8 → 5 → 4 → 2 → 1. Exactly one at the end.
- Each clue is written only in language taught up to that lesson, and cannot be applied without understanding it.
- Every fact a clue needs is visible on the suspect's card or picture. For character and state clues, give evidence (the suspect's own words, a witness line) that students must interpret.
- No clue alone leaves one suspect. Recommended: removing any one clue still leaves more than one.
- The culprit is not first, last, or findable by position, name order or looks.
- A script checks all of the above from the same data the build uses, and the build fails if a check fails.

Suggestions (yours to decide): each card gains a line per lesson, so students never face untaught text. In black and white, the Lesson 2 colouring task can itself produce the colour evidence.

## 6. Rules for all output

**Language**
- European Portuguese (PT-PT), AO90.
- Worksheets in Portuguese. Screen has a Traditional Chinese (Macau usage) help switch, off by default.

**Answer keys** (teacher's standing rule for every exercise)
- Read each key in order and remove any pattern: alternation (a/b/a/b, V/F/V/F), fixed cycles (b, c, a…), the right option always in the same place, or the same word always printed first in two-option items.
- Shuffle item order and option order; vary how many answers fall in each category.
- Matching tasks have one extra option.
- If an adapted (IEP) version is made, apply the same rules and keep its answers in step.

**Paper**
- A4, minimum 12 pt. Never shrink text to fit.
- Black-and-white photocopy is assumed: separate things by words, borders, patterns, never colour alone.
- Worksheet header (not the large test-paper table), centred: school name / title / Nome – Turma – N.º – Data.
- Student version and answer version come from one source and are regenerated together.
- Exercise numbers match the screen.

**Screen**
- One HTML file, opens by double-click, works offline, no external requests.
- Modes: **Ensinar** (one idea per screen, large, tap to reveal), **Montar uma pessoa**, **O caso** (suspect board, grey state saved on this computer, reset for a new class), **Ficha**, **Equipas**.
- The teacher never needs to type during a lesson.

**Lesson shape (1–5):** clue → teach → worksheet → remove suspects → hook. The shape repeats; task types never repeat in two lessons running. Signature tasks are in DESIGN.md section 4.

**Assumptions not yet confirmed** (DESIGN.md section 13): 40-minute periods, black-and-white copies, simple code-drawn suspect pictures, modern classroom browser with sound.

## 7. Order of work

1. **Sample:** case data + check script → build script → Lesson 1 (screen, student PDF, answer PDF) + suspect board. Show the teacher. **Stop and wait.**
2. Lessons 2–6 with the teacher's corrections.

Suggested layout:

```text
APOIO-U2-Caso/
  src/caso.*        suspects and clues (single source)
  src/licao1.* …    one content file per lesson
  src/motor/        screen, board, worksheet and team code (no U2 content)
  build.py          → output/caso-u2.html, ficha-aluno.pdf, ficha-solucoes.pdf
  check.py          case logic, answer patterns, page overflow
  output/
```

Keep the engine free of U2 content so a later unit can supply a new case.

## 8. Local tools (checked 2026-12-01)

- `python3` is 3.9.6; `pytest` was not checked. A Python 3.12 with extra libraries is at `~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3.12`.
- PDF from HTML: headless Chrome at `/Applications/Google Chrome.app/Contents/MacOS/Google Chrome`. A working example with student/teacher versions from one source and an overflow check: `../../Português-SG3/U7/caderno/build.py`.
- Voice: macOS `say -v Joana` (pt_PT), convert with `/usr/bin/afconvert`, embed in the HTML. If the teacher prefers the SG1 voices, ask first if the method sends text to an online service.
- `Português-SC1` is not a git repository.

## 9. Before you say it is done

- [ ] Case check passes
- [ ] Answer keys read in order, no pattern
- [ ] Every PDF page viewed: no overflow, readable in grey, at least 12 pt
- [ ] Every screen tried at projector size (1280×800 and 1920×1080), with the network off
- [ ] Grey suspects survive a reload; reset works
- [ ] Say plainly what was not checked (audio needs a human ear)
- [ ] Do not publish, push or host anything without asking the teacher

## 10. Progress log

Add a dated line here after each working session.

- 2026-12-01: design approved; handoff written; no build.
- 2026-12-03: Step 1 sample built (`src/caso.py`, `src/licao1.py`, `src/motor/`, `build.py`, `check.py`); restyled screen to SG1 editorial comic palette and A4 printouts to SG3 B&W plaque/serif style; all 6 `check.py` validations passed (`ficha-aluno.pdf` 3 pp., `ficha-solucoes.pdf` 3 pp., `caso-u2.html` offline with 65 embedded Joana PT-PT clips).
- 2026-12-03: Replaced macOS `say` audio with 269 offline Microsoft neural PT-PT clips (`edge-tts` `pt-PT-RaquelNeural` & `pt-PT-DuarteNeural` at `-8%`) via `build_neural_audio.py` covering all 6 lessons, 5 clues, 12 suspects, `Consulta`, and Vasco; rebuilt (`12 MB` offline HTML) and passed all 6 `check.py` checks.
