# Visual Design System (Themes, Palettes, Typography, Effects & Compositions)

Never build unstyled or generic scenes. Every project must define a cohesive visual language in `style_brief.json` and `src/lib/theme.ts` before coding scenes.

---

## 1. Curated Theme Directions (Adapt & Customize—Never Copy Blindly)

| Theme Direction | Background (`bg`) | Surface (`surface`) | Primary Text | Accent (`accent`) | Secondary Accent | Best For |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Midnight SaaS / Tech** | `#0B0E14` | `#131924` | `#F8FAFC` | `#22D3EE` | `#818CF8` | AI tools, dev explainers, SaaS demos |
| **Editorial Light** | `#F7F5F0` | `#FFFFFF` | `#111827` | `#E11D48` | `#0D9488` | Storytelling, business breakdowns, case studies |
| **Bold Kinetic / Creator** | `#050505` | `#141414` | `#FFFFFF` | `#D9F99D` | `#F59E0B` | Hooks, Reels/Shorts, fast-paced commentary |
| **Fintech / Data-First** | `#0A1628` | `#11223D` | `#F1F5F9` | `#34D399` | `#FBBF24` | Finance, comparisons, metrics, charts |

Always adjust colors to match `2. Reference/*_dna.json` (`palette_hex`) when a visual reference is provided.

---

## 2. Typography & Google Fonts (`@remotion/google-fonts`)

Install `@remotion/google-fonts` inside the external Remotion workspace:
```bash
npm install @remotion/google-fonts
```

### Curated Font Pairings
- **Modern Tech / SaaS:** `Space Grotesk` (Display 700/800) + `Inter` (Body 400/500) + `JetBrains Mono` (Stats/Code)
- **Editorial / Premium:** `Syne` or `Instrument Serif` (Display) + `Plus Jakarta Sans` (Body)
- **High-Impact Shorts/Reels:** `Bebas Neue` or `Montserrat` (Display 800/900) + `DM Sans` (Body 500)

### Type Scale & Hierarchy Rules
- **Hero Headline:** `72–110px` (`16:9`) or `68–96px` (`9:16`), tight line-height (`1.05`), negative letter-spacing (`-0.03em`).
- **Section Title:** `48–64px`, bold (`700`).
- **Body / Subhead:** `28–36px`, muted contrast (`textMuted`, ~75% opacity), max `45ch` width.
- **Stat / KPI Numbers:** Always set `fontVariantNumeric: "tabular-nums"` so animated counters never jitter horizontally.
- **Pill / Eyebrow Label:** `18–22px`, `ALL CAPS`, `+0.1em` letter-spacing, accent tint.

---

## 3. Lightweight Gradients & Visual Effects (`src/lib/effects.tsx`)

Keep effects **fast and GPU-composited** (no per-frame `filter: blur()` or `backdrop-filter`):
1. **Animated Mesh / Radial Glow (`GlowOrb`):** Soft `radial-gradient(circle, rgba(...) 0%, transparent 70%)` animated gently with `translate3d` and `scale`.
2. **Subtle Grid / Dot Backdrop (`GridOverlay`):** Crisp `1px` CSS `linear-gradient` grid at `4–6%` opacity (`backgroundSize: "64px 64px"`).
3. **Gradient Text Clip:** `background: linear-gradient(...)`, `WebkitBackgroundClip: "text"`, `WebkitTextFillColor: "transparent"` for key Roman English hook words.
4. **Top/Bottom Vignette:** Soft radial/linear edge darkening to anchor foreground cards and typography.
5. **Crisp Borders & Elevation:** `1px solid rgba(255,255,255,0.10)` + lightweight `boxShadow: "0 20px 50px rgba(0,0,0,0.35)"` on cards and mockups.

---

## 4. Composition Layouts (Vary Across Scenes)

Never repeat the same layout twice in a row. Alternate between:
1. **Hero Center:** Centered kinetic headline + eyebrow pill + animated vector accent underneath.
2. **Split Screen (55 / 45):** Left kinetic Roman English takeaway + Right `BrowserFrame`, `MediaCard`, or `BarGraph`.
3. **Bento Grid (2×2 or 1+2):** Multiple `BentoBox` cards popping in with staggered 4–6 frame delays.
4. **Floating Mockup Stage:** Angled/zoomed `BrowserFrame` or `PhoneFrame` showcasing a real website screenshot or screen recording.
5. **Timeline / Process Track:** Connected horizontal or vertical numbered nodes (`1 → 2 → 3`) with SVG `drawStroke` connecting lines.
