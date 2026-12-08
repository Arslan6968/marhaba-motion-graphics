# Pinterest-First & Frame-by-Frame Reference Research System

Pinterest is the **primary visual research platform** for this skill. YouTube, Behance, and Dribbble are secondary platforms used when deeper motion-timing or case-study breakdowns are needed.

---

## 1. Frame-by-Frame Reference Inspection (`scripts/fetch_reference.py`)

Whenever a reference video URL or local video file is provided (or found during research), run:
```bash
python scripts/fetch_reference.py --url "<VIDEO_URL>" --out "<Project_Dir>/2. Reference"
# or for a local reference video:
python scripts/fetch_reference.py --file "<LOCAL_VIDEO>" --out "<Project_Dir>/2. Reference"
```

This generates inside `2. Reference/`:
1. **`<stem>_keyframes.jpg`** — Overview contact sheet.
2. **`<stem>_seq_01.jpg`, ...** — Timestamped sequential frame sheets (`F0012 | 0.40s` stamped on every tile) for watching the video frame by frame.
3. **`<stem>_motion_burst.jpg`** — High-density **8 fps** strip around the opening/first cut so you can read exact easing, overshoot, stagger cadence, and exit timing.
4. **`<stem>_dna.json`** — Quantitative telemetry:
   - `palette_hex`: Top 6 dominant hex colors.
   - `color_grading`: `polarity` (`dark_mode` / `light_mode`), `mean_luma_0_255`, `contrast_std`, `saturation_style`, `shadows_hex`, `midtones_hex`, `highlights_hex`.
   - `pacing` & `motion_profile`: `scene_cuts`, `cuts_per_minute`, `avg_shot_sec`, `pacing_style` (`calm` / `moderate` / `high_kinetic`), `peak_motion_sec`.

### Mandatory Watch & Read Protocol
1. Inspect the reference video directly with `read_file` (when short) **AND** open `<stem>_seq_*.jpg` + `<stem>_motion_burst.jpg` via `read_file`.
2. Explicitly analyze:
   - **Theme & Mood:** Editorial dark tech, warm documentary, bold creator, fintech minimal, etc.
   - **Color Grading:** Shadow tint, highlight/accent pop, contrast curve, vignette/glow usage.
   - **Typography & Fonts:** Font class (geometric sans, condensed display, editorial serif, monospace), casing, weight contrast, tracking.
   - **Animation Mechanics:** Entrance physics (snappy overshoot spring vs smooth cubic slide), word stagger delay in frames, hold micro-motion, transition style, exit speed.
   - **Composition & Safe Zones:** Margin spacing, grid alignment, card elevation.

---

## 2. Multi-Angle Pinterest Research (Primary)

Run 3–5 targeted searches via the `browser` subagent (`https://www.pinterest.com/search/pins/?q=<query>`) and `search_web` covering:
1. **Typography & Kinetic Layout**
2. **Color & Contrast System**
3. **Vector & Infographic Style**
4. **Format-Specific Framing (`9:16` vs `16:9`)**

Save key visual inspiration screenshots into `2. Reference/`.

---

## 3. Synthesize `style_brief.json` (Never Copy Verbatim)

Before coding any scenes, write `<External_Workspace>/style_brief.json` capturing the full breakdown:
```json
{
  "theme": "midnight_saas",
  "palette": {
    "bg": "#0B0E14",
    "surface": "#131924",
    "textPrimary": "#F8FAFC",
    "textMuted": "#94A3B8",
    "accent": "#22D3EE",
    "accentSecondary": "#818CF8"
  },
  "color_grading": {
    "polarity": "dark_mode",
    "saturation_style": "vibrant",
    "contrast": "high",
    "lighting": "soft radial accent glow behind hero cards"
  },
  "typography": {
    "display_font": "Space Grotesk",
    "body_font": "Inter",
    "mono_font": "JetBrains Mono",
    "casing": "Title Case + ALL CAPS pills",
    "weight_contrast": "800 display + 500 label"
  },
  "animation_mechanics": {
    "entrance": "snappy spring overshoot (damping: 12, stiffness: 180)",
    "stagger_frames": 3,
    "hold_motion": "subtle 3px ambient float",
    "exit": "fast 8-frame popOut / slideOut"
  },
  "safe_zone_mode": "16:9_landscape"
}
```
Combine the best traits into an original, improved visual system—never copy a reference's exact layout, wording, or watermarked assets.
