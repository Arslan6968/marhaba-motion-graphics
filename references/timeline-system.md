# Professional Timeline Adjustment System

Never hardcode scattered frame numbers across `Root.tsx` and `Composition.tsx`. Use `<External_Workspace>/timeline.json` as the **single source of truth**, managed via `scripts/timeline.py`, which automatically emits `src/timeline.generated.ts`.

---

## 1. Building the Initial Timeline

From `script_beats.json`:
```bash
python scripts/timeline.py build \
  --workspace "<External_Workspace>/<Project_Name>" \
  --beats "<External_Workspace>/script_beats.json" \
  --fps 30 --overlap 6
```
Or from `audio_timeline.json` (Voice-over / Case 1 Raw Video):
```bash
python scripts/timeline.py build \
  --workspace "<External_Workspace>/<Project_Name>" \
  --audio-timeline "<External_Workspace>/audio_timeline.json" \
  --mode raw_video
```

---

## 2. Ripple-Editing & Adjustments (Zero Manual Math)

When a scene needs more breathing room, tighter pacing, an extra beat, or shifted SFX:

```bash
# Resize scene S02 to 120 frames (automatically shifts S03+ and all linked SFX cues):
python scripts/timeline.py adjust --workspace "<Workspace>" --scene S02 --duration 120

# Nudge scene S02 earlier by 10 frames (ripple-shifts downstream):
python scripts/timeline.py adjust --workspace "<Workspace>" --scene S02 --offset -10

# Insert a new scene after S01 with a circle_draw SFX:
python scripts/timeline.py adjust --workspace "<Workspace>" --insert-after S01 --new-id S01B --duration 75 --sfx circle_draw

# Attach an extra circle_draw SFX 8 frames into scene S03:
python scripts/timeline.py add-sfx --workspace "<Workspace>" --scene S03 --offset 8 --name circle_draw --volume 0.28

# Validate bounds, SFX files, and regenerate src/timeline.generated.ts:
python scripts/timeline.py validate --workspace "<Workspace>"
```

---

## 3. Binding Remotion to `src/timeline.generated.ts`

- `src/Root.tsx` imports `TIMELINE_FPS` and `TOTAL_FRAMES` directly from `./timeline.generated`, so every ripple edit automatically updates the composition length.
- `src/Composition.tsx` reads `SCENES` (for `<Sequence from={s.startFrame} durationInFrames={s.durationInFrames}>`) and mounts `<SfxTrack cues={SFX_CUES} />` from `./lib/sfx`.
