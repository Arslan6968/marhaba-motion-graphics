# Pinterest-First & Intelligent Reference Understanding System

Pinterest is the **primary visual research platform** for this skill. YouTube, Behance, and Dribbble are secondary platforms used when deeper motion-timing or case-study breakdowns are needed.

---

## 1. Multi-Modal Reference Extraction (`scripts/fetch_reference.py`)

Whenever the user provides a reference **video OR image** (or one is downloaded during research), run:
```bash
python scripts/fetch_reference.py --url "<VIDEO_URL>" --out "<Project_Dir>/2. Reference"
# or for a local reference video OR image (.png/.jpg/.webp):
python scripts/fetch_reference.py --file "<LOCAL_VIDEO_OR_IMAGE>" --out "<Project_Dir>/2. Reference"
```

### What It Extracts
- **For Image References:** `dimensions`, `palette_hex`, and full `color_grading` telemetry (`polarity`, `mean_luma_0_255`, `contrast_std`, `saturation_style`, `shadows_hex`, `midtones_hex`, `highlights_hex`).
- **For Video References:**
  1. `<stem>_keyframes.jpg` — Overview contact sheet.
  2. `<stem>_seq_01.jpg`, ... — Timestamped sequential frame sheets (`F0012 | 0.40s` stamped on every tile).
  3. `<stem>_burst_01.jpg` ... `03.jpg` — Up to **3 high-density 8 fps motion-burst strips** covering the opening + top cuts / peak motion moments so you can inspect exact easing, overshoot, stagger cadence, and exit timing.
  4. `<stem>_dna.json` — `palette_hex`, `color_grading`, `pacing`, `motion_profile` (`calm` / `moderate` / `high_kinetic`), and `audio_rhythm` (`hit_count`, `hits_per_sec`, `sfx_density`: `sparse` / `moderate` / `punchy`).

---

## 2. Mandatory Watch, Intent & `reference_blueprint.json`

Before coding scenes:
1. Inspect the reference image/video directly via `read_file` **AND** inspect `<stem>_seq_*.jpg` + `<stem>_burst_*.jpg`.
2. Write `<External_Workspace>/reference_blueprint.json` mapping the user's intent to exact visual & motion rules:
   ```json
   {
     "user_intent": "Match the snappy dark-mode tech intro, glowing cyan accents, and fast pop-up counters",
     "observed_scenes": [
       { "range": "0.0s-1.5s", "what_happens": "3-word headline pops in with 3-frame word stagger + impact SFX", "transition": "fast slide up" },
       { "range": "1.5s-3.5s", "what_happens": "Bento stats card + rising bar graph with gradient fill", "transition": "wipe" }
     ],
     "theme_and_grading": { "polarity": "dark_mode", "shadows": "#0B0E14", "accent": "#22D3EE", "lighting": "subtle radial glow" },
     "typography_dna": { "display": "Space Grotesk 800", "body": "Inter 500", "casing": "Title Case + ALL CAPS pills" },
     "animation_mechanics": { "entrance": "spring(damping: 12, stiffness: 180)", "stagger_frames": 3, "exit": "8-frame popOut" },
     "sfx_and_pacing": { "sfx_density": "punchy", "cut_cadence": "every 2.5-3.5s", "key_sfx": ["impact", "box_in", "graph_up", "scene_change"] }
   }
   ```

---

## 3. Multi-Angle Pinterest Research (Primary)

Run 3–5 targeted searches via the `browser` subagent (`https://www.pinterest.com/search/pins/?q=<query>`) and `search_web` covering:
1. **Typography & Kinetic Layout**
2. **Color & Contrast System**
3. **Vector & Infographic Style**
4. **Format-Specific Framing (`9:16` vs `16:9`)**

Save inspiration screenshots into `2. Reference/` and run `fetch_reference.py --file` on them if needed to extract exact hex grading.

---

## 4. Synthesize `style_brief.json` (Never Copy Verbatim)

Synthesize `<External_Workspace>/style_brief.json` and update `src/lib/theme.ts` so every scene shares the unified theme, color grading, fonts, animation timing, and SFX density—creating original visuals rather than copying verbatim.
