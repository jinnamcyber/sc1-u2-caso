# SC1 APOIO · U2: O caso da mochila (design)

Date: 2026-12-01 · Status: **approved by the teacher** · Nothing built yet · Build handed to Antigravity: see [HANDOFF-ANTIGRAVITY.md](HANDOFF-ANTIGRAVITY.md)

## 1. Why

SC1 APOIO supports another teacher's Português lessons on *Aprender Português 1*, Unit 2, "Descrição de objetos e pessoas" (book pp. 20–29). The teacher does not teach from the book and needs own material that can be used again next year and beyond.

The earlier CODEX material was repetitive and hard to teach with: all 16 screens ended in a writing box, one situation (the *recado* at the *portaria*) kept coming back, and nothing depended on getting an answer.

**The fix:** a case that the class solves. The Portuguese of each lesson is needed to read the next clue.

## 2. Who uses what

| | User | Purpose |
|---|---|---|
| Screen (one HTML file) | The teacher, projected | Teach, run the case, do the worksheet together |
| Printed worksheet (PDF) | Students | Practise and follow the case on paper |
| Answer version (PDF) | The teacher | Answers and short teaching notes |

Students need no device and no account.

## 3. The case

**Quem levou a mochila da Mei?** Someone at school took it by mistake (a mix-up, not a theft).

- 12 suspects, each with a portrait and a short card (name, a few facts, a line in their own words).
- Each lesson delivers one clue written in that lesson's language. The class removes the suspects who do not fit.
- The number left falls every lesson, roughly 12 → 8 → 5 → 4 → 2 → 1.
- No clue can be used without the lesson's language, and no single clue solves the case.
- The culprit and the order of suspects must not be guessable from position.
- On screen, removed suspects turn grey and stay grey between lessons, with a reset button for a new class. On paper, students cross them off.

## 4. Lessons

Six lessons. Each can take one or two periods, so they fit the 8–10 periods the teaching schedule gives U2.

| # | Lesson | Language (from book U2) | Signature task |
|---|---|---|---|
| 1 | Como é a pessoa? | *ser* / *ter*; height, build, hair, eyes, glasses, beard | Draw a face from a description |
| 2 | A roupa e as cores | colours; noun and adjective agreement; *de que cor* | Colour the clothes as told; catch the wrong agreement |
| 3 | O carácter | *ser* + character adjectives; *-o / -a*, *-e* | Decide who said what from how they talk |
| 4 | Hoje está… | *ser* vs *estar*; *estar com fome / sede / sono / frio*, *cansado*, *contente* | Mime and guess; sort permanent and temporary |
| 5 | Onde está? O que faz? | *estar em*; present of *-er / -ir* verbs | Place people on a school plan |
| 6 | Caso resolvido | all of the above; a short *recado* | Write the note naming the person; final team round |

Lessons 1–5 run the same five steps: **clue → teach → worksheet → remove suspects → hook for next time.** The steps repeat; the tasks inside them do not. No task type appears in two lessons in a row. Lesson 6 closes the case: the class explains the evidence and writes the note.

## 5. The screen

One HTML file that opens by double-click and works offline.

- **Ensinar:** one idea per screen, large text, tap to reveal.
- **Montar uma pessoa:** tap hair, glasses, clothes and colour; the drawing and the sentences change together, so *camisola preta* visibly becomes *casaco preto*.
- **O caso:** the suspect board and the clues.
- **Ficha:** the same pages as the printout, with tap-to-reveal answers, "reveal all", and a zoom to one exercise for the back row.
- **Equipas:** a score counter for 1–4 teams in quick rounds (guess who, spot the error).
- **Guide and voice:** one recurring character; tap a word or sentence to hear pt-PT. First version uses the Mac's Joana voice, recorded into the file.

The teacher never has to type during a lesson.

Source of the ideas: the SG1 revision site (`jinnamcyber/sg1u1-6`). Its code and mascot are not copied.

## 6. Paper

- A4, numbered like the screen. Minimum 12 pt.
- Must work in black-and-white photocopy: colour is named in words, and students colour or label it.
- Student version and answer version come from the same source.
- Answers follow no visible pattern; matching tasks have one extra option.

## 7. Language

European Portuguese, AO90. Worksheets in Portuguese. The screen has a Chinese (Traditional, Macau usage) help switch, off by default. Portuguese stays at beginner level (A1) for a class that began the year with literacy work.

## 8. Reuse

Content lives in one editable data file per lesson, plus one for the case. One build script produces the HTML, the student PDF and the answer PDF. The screen and case machinery is kept apart from the U2 content, so a later unit can supply a new case.

Folder: `Português-SC1/APOIO-U2-Caso/`. Earlier SC1 folders are left as they are.

## 9. Checks before delivery

- A script confirms each clue removes the intended suspects and exactly one remains.
- Answer keys are read in order for patterns.
- Every PDF page is looked at for overflow, black-and-white legibility and 12 pt.
- Every screen is tried at projector size.

## 10. Not included

A replacement for the textbook · phonetics (left to the main teacher) · tests · student devices · online hosting · Units 3 and later.

## 11. Order of work

1. **Sample:** the whole case first (all 12 suspects and all 5 clues, so later lessons cannot break the logic), then Lesson 1 complete (screen, worksheet, answers) with the suspect board. The teacher tries it and gives corrections.
2. Lessons 2–6 after those corrections (weekly limit resets 5 December).

## 12. Approaches considered

**What drives the class**

| Option | For | Against | |
|---|---|---|---|
| A case to solve | Strongest reason to read and understand | Each unit needs a new case | **Chosen by the teacher** |
| Students make character cards | Personal, easy to reuse | Depends on students finishing | |
| Team campaign | Simplest to reuse | Scores drive it, not the Portuguese | Kept only for quick rounds |

**How it is made**

| Option | For | Against | |
|---|---|---|---|
| One source + build script | Screen, paper and answers stay in step | Changes need a rebuild | **Proposed** |
| Hand-written HTML printed from the browser | No script | Print layout hard to control; hard to change | |
| Slides + separate Word worksheet | Easy to edit by hand | Two copies drift; little interaction | |

## 13. My assumptions (correct any)

1. A period is about 40 minutes.
2. School photocopies are black and white.
3. Suspects are drawn as simple vector pictures made by the script, not AI images: the same face every time and colours can change, but the look is plainer.
4. The Chinese help switch is wanted on screen only.
5. The classroom computer has a modern browser and sound.

## Left to the builder

Suspect names and traits, exact clue wording, exercise items, visual style, file layout inside the folder, and the guide character.
