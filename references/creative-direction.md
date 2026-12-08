# Creative Direction & Language Rules

## 1. Language System: Urdu / Hindi Input → Roman English Output

- **Input:** Users may write scripts or record voice-overs in **Urdu**, **Hindi**, **Roman Urdu/Hindi**, or **English**.
- **Understanding:** Analyze the full emotional nuance, idioms, and emphasis of the Urdu/Hindi script or audio.
- **On-Screen Text (Strict Rule):**
  - **ALL on-screen text MUST be in Roman English** (standard English or Romanized Urdu/Hindi using Latin A–Z characters).
  - **NEVER** render Urdu (Perso-Arabic) or Hindi (Devanagari) scripts in the video.
  - Keep on-screen text concise (2–6 words per visual beat) so viewers can read it effortlessly while listening.

---

## 2. Intelligent Creative Restraint

Do **not** animate every single sentence with flashy effects. Choose visuals based on meaning:

| Script / Audio Moment | Recommended Visual Choice |
| :--- | :--- |
| Strong hook, claim, or emotional punch | Bold kinetic typography with scale/opacity spring |
| Numbers, percentages, comparisons, timelines | Clean animated infographic, bar/counter, or progress ring |
| Abstract concept, workflow, or steps | Minimalist animated SVG icons + connecting lines |
| Transitional or reflective pause | Calm background shift or simple 1-line minimal hold |
| Fast-paced list or rapid examples | Tight rhythmic word-by-word pop synced to audio beats |

---

## 3. Timeline Management

### Mode A: Voice-Over Provided (Audio-First)
1. Original voice-over timing is the **source of truth**.
2. Map each sentence/phrase to exact `[startFrame, endFrame]` using `audio_timeline.json` from `scripts/analyze_audio.py`.
3. Respect natural pauses: hold or gently breathe during silences rather than jumping abruptly.
4. Ensure the original voice-over file is mounted in Remotion (`<Audio>`) and present in the final export.

### Mode B: Script Only (AI-Paced)
1. Estimate reading time at ~2.5 words/second plus 0.5–1.0s buffer per scene transition.
2. Alternate visual density (heavy infographic → clean typography → minimal breather) so the video feels professionally directed.

### Mode C: Raw Video Overlay (Audio-Cue Driven)
1. Use `audio_timeline.json` (`suggested_cue_points`, `pauses`, `speech_segments`) + direct audio/frame inspection to find **only** the moments that benefit from motion graphics (hooks, stats, key Roman English terms, 1-2-3 steps).
2. Leave normal talking-head moments clean.
3. Respect **Safe Zones**:
   - Never cover the speaker's face/eyes.
   - For `9:16` Shorts/Reels/TikTok, keep overlays out of the bottom `22%`, right `15%`, and top `12%`.
4. Every overlay element **must** animate in and out cleanly (`popIn`/`popOut`, `slideIn`/`slideOut`, `fadeInOut`) per [animation-primitives.md](./animation-primitives.md).
