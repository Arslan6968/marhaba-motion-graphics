# Voice-Over Generation Protocol (Zero-Key `edge-tts` Primary)

Every AI agent can generate natural **Urdu, Hindi, and English** voice-overs **without any API key, billing account, or browser login** using `edge-tts` via `scripts/generate_voiceover.py`.

---

## 1. Primary Engine: `edge-tts` (Zero-Key, Free, Agent-Ready)

Install once:
```bash
pip install edge-tts
```

Run `scripts/generate_voiceover.py`:
```bash
# Pakistani Urdu (Male, Default: ur-PK-AsadNeural)
python scripts/generate_voiceover.py \
  --script "<Project_Dir>/1. Raw/script.txt" \
  --out "<Project_Dir>/1. Raw/voiceover.wav" \
  --workspace-public "<External_Workspace>/public" \
  --lang ur

# Hindi (Male: hi-IN-MadhurNeural)
python scripts/generate_voiceover.py \
  --script "<Project_Dir>/1. Raw/script.txt" \
  --out "<Project_Dir>/1. Raw/voiceover.wav" \
  --workspace-public "<External_Workspace>/public" \
  --lang hi
```

### Supported Neural Voices (`--voice`)

| Language / Region | Male (Default) | Female (`--voice ...`) |
| :--- | :--- | :--- |
| **Urdu (Pakistan)** | `ur-PK-AsadNeural` | `ur-PK-UzmaNeural` |
| **Urdu (India)** | `ur-IN-SalmanNeural` | `ur-IN-GulNeural` |
| **Hindi (India)** | `hi-IN-MadhurNeural` | `hi-IN-SwaraNeural` |
| **English (US)** | `en-US-AndrewNeural` | `en-US-AriaNeural` |

- Optional pacing controls: `--rate "+5%"` or `--pitch "+0Hz"`.
- Output is automatically converted via `ffmpeg` to `24 kHz` 16-bit mono `.wav` and copied into `<External_Workspace>/public/voiceover.wav`.

---

## 2. Optional Secondary Engine: Gemini TTS (`--engine gemini`)

If `GEMINI_API_KEY` + `google-genai` are configured (or you prefer Google AI Studio at `https://aistudio.google.com/generate-speech`):
- Pass `--engine gemini` (locked speaker: **`Charon`**, `Temperature: 0.45`, Pakistani male Urdu presenter style prompt).

---

## 3. Script Preparation Rules

1. **Strip Non-Spoken Metadata:** `generate_voiceover.py` automatically strips `[Visual: ...]`, `[SECTION ...]`, `Suggested Title:`, and markdown `#` headers into `1. Raw/script_tts.txt`.
2. **Keep Mixed Brand Terms Clean:** Leave English tech/product names (`Remotion`, `TypeScript`, `Google`) in plain English inside Urdu/Hindi sentences.
3. **Inline Pacing:** Use natural punctuation (`،`, `۔`, `؟`, `!`) or `<short pause>` / `<long pause>` (automatically converted to natural pauses for `edge-tts`).
