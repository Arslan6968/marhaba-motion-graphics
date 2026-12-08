# Animation-Synced Sound Effects (SFX) Design System

Every graphic animation feels 2× more professional when paired with subtle, frame-accurate micro-SFX.

---

## 1. Built-In SFX Pack (`scripts/generate_sfx.py`)

`init_project.py` (or `python scripts/generate_sfx.py --out "<Workspace>/public/sfx"`) creates clean `.wav` files in `public/sfx/`:

| SFX Name | Trigger Animation / Graphic | Recommended Volume |
| :--- | :--- | :--- |
| `pop_in` | `popIn` cards (`BentoBox`), headline pills, `FocusBox`, badges | `0.28` |
| `pop_out` | `popOut` exits before cuts | `0.20` |
| `whoosh_in` | `slideIn` panels, `BrowserFrame`, `PhoneFrame`, scene transitions | `0.25` |
| `whoosh_out` | `slideOut` / wipe exits | `0.20` |
| `circle_draw` | SVG circle/ring draw-on (`ProgressRing`, `strokeDashoffset` circles/arcs) | `0.28` |
| `click` | `CursorPointer` click ripples, button highlights | `0.32` |
| `tick` | `StatCard` / `BarGraph` data beats | `0.18` |
| `chime` | Major milestone, CTA reveal, final takeaway | `0.32` |
| `impact` | Bold opening hook title or dramatic stat reveal | `0.35` |

You may also drop custom `.wav` / `.mp3` files into `public/sfx/` and reference them by filename.

---

## 2. Remotion Usage (`src/lib/sfx.tsx` & `timeline.json`)

### Option A: Automatic via `timeline.json` (`<SfxTrack cues={SFX_CUES} />`)
Mount `<SfxTrack cues={SFX_CUES} />` once inside `src/Composition.tsx` so every SFX cue in `timeline.json` plays at its exact frame—and shifts automatically during ripple edits!

### Option B: Direct Element-Level Triggers
Pass `sfx` right on scaffolded components (`BentoBox`, `StatCard`, `ProgressRing`, `BrowserFrame`, `FocusBox`, `CursorPointer`):
```tsx
<ProgressRing percent={85} label="Speed Boost" sfx />        // plays circle_draw.wav
<BentoBox delay={8} sfx="pop_in">...</BentoBox>            // plays pop_in.wav at frame 8
<CursorPointer points={[{ frame: 24, x: 420, y: 260, click: true }]} sfx /> // plays click.wav at frame 24
```
Or place `<SfxCue name="circle_draw" from={startFrame} volume={0.28} />` directly inside any custom SVG circle animation!

---

## 3. Anti-Spam & Mixing Rules

1. **Voice Is King:** Keep spoken voice-over / raw video speech at `volume = 1.0`, and keep SFX subtle (`0.18–0.35`).
2. **Minimum Spacing:** Avoid firing two identical `pop_in` sounds less than `4 frames` apart on staggered grids—fire on the first card or space them cleanly so they never clash.
3. **Raw Video Case 1 Mixing:** `render_fast.py --raw-video` automatically mixes `overlay.webm`'s SFX audio with the raw video's voice using `amix=...:normalize=0`, preserving 100% of the speaker's voice loudness.
