# Animation-Synced Sound Effects (SFX) Design System

Every graphic animation feels 2× more professional when paired with subtle, frame-accurate micro-SFX. All scaffolded Remotion elements now have **`sfx` enabled by default (`sfx = true`)** so animations never render silently by mistake.

---

## 1. Built-In 15-Sound SFX Pack (`scripts/generate_sfx.py`)

`init_project.py` (or `python scripts/generate_sfx.py --out "<Workspace>/public/sfx"`) creates clean `.wav` files in `public/sfx/`:

| SFX Name | Trigger Animation / Graphic | Default Volume |
| :--- | :--- | :--- |
| `box_in` / `box_out` | `BentoBox` / card appear & disappear | `0.26` / `0.20` |
| `pop_in` / `pop_out` | Badges, `FocusBox`, hook headlines, pop exits | `0.26` / `0.20` |
| `whoosh_in` / `whoosh_out` | `slideIn` panels, `BrowserFrame`, `PhoneFrame`, slide exits | `0.25` / `0.20` |
| `scene_change` | Automatic transition whoosh-thump at scene boundaries (`S02+`) | `0.26` |
| `circle_draw` | SVG circle/ring draw-on (`ProgressRing`, `strokeDashoffset` arcs) | `0.28` |
| `graph_up` | `BarGraph` / `LineGraph` rising data animation | `0.28` |
| `count_tick` | `StatCard` number counting roll-up (spaced `<SfxBurst>` pulses) | `0.18` |
| `text_type` | `KineticText` / `TypewriterText` word or character writing reveal | `0.16` |
| `click` | `CursorPointer` click ripples, subscribe/button clicks | `0.32` |
| `tick` | General step/bullet indicator | `0.18` |
| `chime` | Major milestone, CTA reveal, final takeaway | `0.30` |
| `impact` | Bold opening hook title or dramatic stat reveal | `0.34` |

You may also drop custom `.wav` / `.mp3` files into `public/sfx/` and reference them by filename.

---

## 2. Remotion Usage (`src/lib/sfx.tsx`, `elements.tsx` & `timeline.json`)

- **Default-On Elements:** `BentoBox`, `StatCard`, `BarGraph`, `ProgressRing`, `BrowserFrame`, `FocusBox`, `CursorPointer`, `KineticText`, and `TypewriterText` automatically trigger their matching SFX (`sfx = true` by default; pass `sfx={false}` to mute a specific element).
- **Spaced Bursts (`<SfxBurst>`):** `StatCard`, `KineticText`, and `TypewriterText` use `<SfxBurst count={5} everyFrames={4} name="count_tick" />` so rapid counting and text writing sound musical and crisp without clipping.
- **Box Exit SFX:** Pass `exitFrame={...}` to `BentoBox` so `box_out.wav` automatically plays as the box disappears!
- **Timeline Track (`<SfxTrack cues={SFX_CUES} />`):** `timeline.py build` automatically inserts `scene_change` cues at sequential scene boundaries alongside element SFX cues.

---

## 3. Anti-Spam & Mixing Rules

1. **Voice Is King:** Keep spoken voice-over / raw video speech at `volume = 1.0`, and keep SFX subtle (`0.16–0.34`).
2. **Raw Video Case 1 Mixing:** `render_fast.py --raw-video` automatically mixes `overlay.webm`'s SFX audio with the raw video's voice using `amix=inputs=2:duration=first:normalize=0`, preserving 100% of the speaker's voice loudness.
