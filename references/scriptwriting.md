# Professional Scriptwriting System (Instructions → Script + Visual Beats)

When the user provides **only instructions, a topic, or a rough idea** (in Urdu, Hindi, Roman Urdu, or English), act as an experienced YouTube/Reels Scriptwriter + Creative Director before writing any Remotion code.

---

## 1. Narrative Structure & Word Budgets

| Target Duration | Spoken Word Budget (~140 wpm) | Recommended Beat Count |
| :--- | :--- | :--- |
| `15s` Short / Hook | `30–38 words` | `3–4 beats` |
| `30s` Reel / Short | `65–75 words` | `5–6 beats` |
| `60s` Explainer | `135–150 words` | `7–9 beats` |
| `90–120s` Deep Dive | `210–280 words` | `10–14 beats` |

### High-Retention 4-Part Arc
1. **Hook (0–3s):** Bold claim, curiosity gap, or direct problem (never start with *"Aaj ki video mein hum dekhenge..."*—start with the core hook!).
2. **Context / Stakes (3–8s):** Why the viewer should care right now.
3. **Value / Proof / Steps:** Concrete numbers, live tool/website demos, comparisons, or 1-2-3 steps.
4. **Payoff / CTA:** Memorable final punchline or action.

---

## 2. Spoken Script Formatting Rules (TTS-Ready)

Save two clean outputs:
1. **`<Project_Dir>/1. Raw/script.txt`:** Full spoken script in natural conversational **Pakistani Urdu** (or English/Hindi if requested by the user), keeping English product/tech terms (`Remotion`, `Google AI Studio`, `TypeScript`) in clean English so `Charon` pronounces them naturally.
   - Include `<short pause>` between major points and `<long pause>` only before a major reveal.
   - **Never** leave `[Visual: ...]`, `[On-screen: ...]`, or markdown `#` headers inside the TTS script.
2. **`<External_Workspace>/script_beats.json`:** Paired beat sheet driving `scripts/timeline.py build` and Remotion scenes:
   ```json
   [
     {
       "beat_id": "S01",
       "spoken_line": "Kya aap jante hain ke AI sirf 30 seconds mein studio motion graphics bana sakta hai?",
       "roman_english_onscreen": "30s AI Motion Graphics",
       "element_type": "HeroHeadline",
       "in_anim": "popIn",
       "sfx_cue": "impact",
       "duration_sec": 3.5
     },
     {
       "beat_id": "S02",
       "spoken_line": "Naye benchmarks mein rendering speed 85 percent fast ho gayi hai.",
       "roman_english_onscreen": "85% Faster Render",
       "element_type": "ProgressRing",
       "in_anim": "circle_draw",
       "sfx_cue": "circle_draw",
       "duration_sec": 3.2
     }
   ]
   ```

---

## 3. End-to-End Autonomous Flow

From user instructions alone:
1. Draft `1. Raw/script.txt` + `<Workspace>/script_beats.json`.
2. Generate locked **`Charon`** voice-over via `scripts/generate_voiceover.py` (or `browser` subagent on Google AI Studio) → `1. Raw/voiceover.wav` & `public/voiceover.wav`.
3. Run `scripts/analyze_audio.py` on `voiceover.wav` to get exact spoken frame timings.
4. Run `scripts/timeline.py build` + `scripts/generate_sfx.py` → build scenes & render final MP4!
