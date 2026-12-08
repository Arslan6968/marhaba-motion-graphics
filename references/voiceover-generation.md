# Voice-Over Generation Protocol (Google AI Studio TTS)

When generating a **Voice-Over** for any Motion Graphics project using **Google AI Studio** (`https://aistudio.google.com/generate-speech`) or Gemini TTS, follow these **strict, non-negotiable settings** so every video maintains the exact same signature voice identity.

---

## 0. Automated Generation First (`scripts/generate_voiceover.py`)

Run `scripts/generate_voiceover.py` to clean non-spoken tags (`1. Raw/script_tts.txt`) and generate `1. Raw/voiceover.wav` automatically:
```bash
python scripts/generate_voiceover.py \
  --script "<Project_Dir>/1. Raw/script.txt" \
  --out "<Project_Dir>/1. Raw/voiceover.wav" \
  --workspace-public "<External_Workspace>/public"
```
- If `GEMINI_API_KEY` + `google-genai` are present, it generates the locked **`Charon`** `.wav` directly.
- If `GEMINI_API_KEY` is not set, it writes the cleaned `script_tts.txt` and outputs the exact `Charon` / `Temperature: 0.45` config so you can delegate generation to the `browser` subagent on `https://aistudio.google.com/generate-speech` (or guide the user).

---

## 1. Locked Voice & Model Configuration (Mandatory)

| Setting | Exact Value | Why |
| :--- | :--- | :--- |
| **Platform** | `https://aistudio.google.com/generate-speech` | Free built-in TTS with full Urdu & English pronunciation |
| **Model** | `Gemini 3.8 Flash TTS` (`gemini-3.8-flash-tts`) | Supports per-block `Custom style` & `<short pause>` tags |
| **Speaker (`Speaker 1`)** | **`Charon`** *(Masculine — `Informative · Lower pitch`)* | User's locked favourite speaker — **never change** unless explicitly overridden |
| **Mode** | Single-block narration (`Speaker 1` only) | Keeps narration unified; leave **Filler words** `OFF` |
| **Temperature** | **`0.45`** *(range `0–2`, step `0.05`)* | Low temperature locks vocal consistency across every run |
| **Output Format** | `.wav` (`24 kHz`, 16-bit mono PCM) | Native AI Studio download format |

---

## 2. Locked Style Instruction (Copy Verbatim)

Paste this **exact** string into the **`Style` → `Custom style` (`Describe the voice style`)** box on every single project:

```text
Speak in a confident, professional, youthful Pakistani male Urdu YouTube presenter voice (22-28 years old, clear and crisp Pakistani Urdu accent, natural conversational energy, steady pacing, warm authority, and zero robotic pauses).
```

### Consistency Rules (Strict)
- **Never** improvise a different persona, age, or accent.
- **Always** keep **Masculine**, **Pakistani Urdu**, **Youthful (نوجوان)**, and **Professional** delivery locked.
- Do **not** switch speakers mid-project or between episodes.

---

## 3. Script Preparation Before Generation

1. **Strip Non-Spoken Metadata:** Remove `[Visual: ...]`, `[SECTION ...]`, `[On-screen ...]`, `Suggested Title:`, `Thumbnail Text:`, and markdown `#` headers.
2. **Keep Mixed Brand Terms Clean:** Leave English tech/product names (`Google AI Plus`, `SheerID`, `gemini.google/students`) in plain English inside the Urdu sentences so `Charon` pronounces them naturally.
3. **Optional Inline Pacing Tags (`3.8` models only):**
   - Use `<short pause>` between major points.
   - Use `<long pause>` only before a major reveal or warning.
   - Do not overuse tags; natural punctuation (`،`, `۔`, `؟`, `!`) already guides pacing.
4. **Length Handling:** AI Studio's speech block (`maxlength=null`) supports full 6,000+ character scripts in a single generation.

---

## 4. Download & Project Integration

1. Click **Run** and verify playback quality in the bottom player.
2. Click **Download** (`Generated Audio <Month DD, YYYY> - <H_MMAM/PM>.wav`).
3. Move/save the file as:
   - `<Project_Dir>/1. Raw/voiceover.wav` (master raw audio)
   - Copy to `<External_Remotion_Workspace>/public/voiceover.wav`
   - Also place a copy in `<Project_Dir>/3. Export/` if the user explicitly requested the standalone voice-over export.
4. Run `scripts/analyze_audio.py` on `voiceover.wav` and mount `<Audio src={staticFile("voiceover.wav")} />` in Remotion so the final rendered video in `3. Export/` is frame-synced to the exact voice-over.
