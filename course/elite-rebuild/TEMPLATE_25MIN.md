# Grid Bot Elite — 25-minute lesson template

Advanced lesson for `el-01` through `el-11` and later ids. Target **24–26 minutes** of picture and voice, which is **3,500–3,700 spoken words** at the calm-teacher pace of **148 words per minute**, before the short sentence pauses.

Voice is Piper `lessac` only, mood `calm-teacher`. Kokoro is not used. Charts and diagrams are drawn in code. The palette is navy `#050A12`, teal `#14E0C8`, white `#FFFFFF`, muted `#A0C4BE`. The first headline word is white. The second headline word is teal.

Every lesson is education. The disclaimer sentence is exact:

> Educational content only, not financial advice.

Worked examples are marked **EXAMPLE**. Do not claim profit, income, or a win rate. Do not write those words. Write numbers as words when they would otherwise appear on screen. Do not name an exchange other than Bybit and Pionex.

## Section order

| Order | Role | What the viewer gets | Spoken words |
|---|---|---|---|
| 1 | Cold Open | The problem in one concrete picture, before the logo | 110–140 |
| 2 | Branded Elite Intro | GRID BOT in white, ELITE in teal, lesson title | 70–90 |
| 3 | Learning Goals | Three to five goals the lesson will actually teach | 140–170 |
| 4–8 or 4–9 | Advanced chapters | Five or six chapters. See the kinds below | about 460–520 each |
| Next | Recap Checklist | Four to eight checks the viewer can do on paper | 200–240 |
| Last | Outro | Close the lesson and speak the disclaimer sentence | 130–160 |

Chapter kinds, all required:

- `how_to` — a procedure the viewer can follow
- `worked_example` — a code-drawn chart or diagram, narration contains `EXAMPLE`
- `walkthrough` with `"exchange": "Bybit"`
- `walkthrough` with `"exchange": "Pionex"`
- `pitfalls` — a common Elite miss, with the check beside it
- `mini_recap` — a short checklist before the final recap

Five chapters are enough when one walkthrough is not doubled up: both exchanges still need their own chapter, so a five-chapter cut drops nothing from that list only if you keep all six kinds. The schema requires every kind and both exchanges, so a five-chapter lesson must still include all of those kinds. Use six chapters unless one chapter can carry a kind you have already covered. The template ships six.

A six-chapter budget of 480 words each, plus the open, intro, goals, recap, and outro above, lands near **3,600 words** and about **25 minutes** once the 0.28 second sentence gaps are included.

## Files

- `lesson.schema.json` — JSON Schema for the lesson object
- `template.lesson.json` — structural skeleton (short narration, fails `--full` until you write it)
- `schema.py` — the checker Stage 1 runs before voice
- `voice_lesson.py` — Piper `lessac`, deterministic (`noise_scale` 0)
- `render.py` — code-drawn cards, burned-in captions, disclaimer, loudness-mastered master
- Output default: `/home/claude/out/el-NN`. Override with `--out DIR`. Never write the master inside the repo.

## Stage 1 commands

Run from the repo root. One lesson per agent. Do not email. Do not merge.

```bash
python3 course/elite-rebuild/schema.py --scaffold el-01
# write course/elite-rebuild/lessons/el-01.json to 3500–3700 spoken words

python3 course/elite-rebuild/schema.py course/elite-rebuild/lessons/el-01.json --full
python3 course/elite-rebuild/voice_lesson.py el-01
python3 course/elite-rebuild/render.py el-01
python3 skills/video-production/quality-gate/cli.py check \
  /home/claude/out/el-01/el-01.mp4 \
  --format elite-25 \
  --captions /home/claude/out/el-01/captions.vtt \
  --transcript /home/claude/out/el-01/transcript.txt \
  --out /home/claude/out/el-01/gate
```

The same four commands with `el-02` … `el-11` (and later ids) write `/home/claude/out/el-NN`. `course/elite-rebuild/run_one.sh el-01` runs that sequence.

`elite-25` accepts 1440–1560 seconds, loudness −14 LUFS and −1 dBTP, and the exchange names Bybit and Pionex. Any other exchange name fails the brand scan.
