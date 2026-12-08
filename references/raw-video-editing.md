# Raw Video Purpose Analysis & Dual-Case Editing System

Whenever the user provides **any Raw Video** in `1. Raw/`, **do not guess its workflow**. First inspect its purpose using `scripts/inspect_raw.py`:

```bash
python scripts/inspect_raw.py \
  --raw-dir "<Project_Dir>/1. Raw" \
  --out "<External_Workspace>/raw_analysis.json"
```

This inspects video/audio streams, active speech ratio, separate `script.txt` / `voiceover.*` files, and UI scene-change timestamps (`scene_timestamps`), and classifies the project into **Case 1** or **Case 2**:

---

## Case 1: Talking / Speech Raw Video (`case_1_talking_video`)

**When it applies:** The raw video contains spoken audio (talking head, camera A-roll, presenter) and no separate voice-over replaces it.

### Workflow
1. **Listen & Extract Topics:**
   - Run `scripts/analyze_audio.py --audio "<Raw_Video>" --fps 30 --transcribe --out "<External_Workspace>/audio_timeline.json"`.
   - Inspect the raw video's audio directly with `read_file` to understand Urdu/Hindi/English topics, emphasis, and emotional beats.
2. **Map Safe Zones:**
   - Run `scripts/fetch_reference.py --file "<Raw_Video>" --out "<Project_Dir>/2. Reference"` and inspect `*_keyframes.jpg` via `read_file` to locate the speaker's face/eyes.
   - For `9:16` Reels/Shorts/TikTok, keep overlays out of the bottom `22%`, right `15%`, and top `12%`.
3. **Add Topic-Driven Overlays (Restraint Rule):**
   - Keep `<AbsoluteFill style={{ backgroundColor: "transparent" }}>` transparent.
   - Add `<Sequence>` overlays **only** at hooks, topic shifts, stats, named tools, and key takeaways—leave normal talking moments clean.
4. **Fast Transparent Composite:**
   ```bash
   python scripts/render_fast.py \
     --workspace "<External_Workspace>/<Project_Name>" \
     --raw-video "<Project_Dir>/1. Raw/<raw_video>" \
     --mode final \
     --export "<Project_Dir>/3. Export/<Project_Name>_Final.mp4"
   ```

---

## Case 2: Raw Screen Recording + Script / Voice-Over (`case_2_screen_recording_narration`)

**When it applies:** The user provides a raw screen recording (silent or ambient) alongside a **Script** and/or **Voice-over** (or asks to generate AI voice-over).

### Workflow
1. **Master Audio / Script Timeline First:**
   - If `script.txt` is given without audio and voice-over is requested, generate `Charon` voice-over per [voiceover-generation.md](./voiceover-generation.md) into `1. Raw/voiceover.wav` and copy to `<External_Workspace>/public/voiceover.wav`.
   - Run `scripts/analyze_audio.py` on `voiceover.*` (or calculate script beat timings at ~2.5 words/sec) to lock the master timeline.
   - If the raw screen recording is silent and **neither** script nor voice-over was given (`needs_script_or_vo`), ask the user for the topic/script before coding.
2. **Analyze Screen Recording Events & Keyframes:**
   - Copy the raw screen recording to `<External_Workspace>/public/assets/screen_raw.mp4`.
   - Run `scripts/fetch_reference.py --file "<Raw_Screen_Recording>" --out "<Project_Dir>/2. Reference"` and review `*_keyframes.jpg` + `raw_analysis.json` (`scene_timestamps`) to see what happens at each timestamp in the raw recording.
3. **Manage Timelines & Add Motion Graphics Where Needed:**
   - In `src/Composition.tsx`, mount `<Audio src={staticFile("voiceover.<ext>")} />` (when voice-over exists).
   - **Mute the raw screen recording** (`muted`) so background clicks/mic noise never clash with the voice-over.
   - Map each voice-over/script beat to the matching screen-recording slice using `<ScreenDemo mediaType="video" src={staticFile("assets/screen_raw.mp4")} startFrom={...} endAt={...} playbackRate={...} />` inside `<BrowserFrame>`, `<PhoneFrame>`, or full-bleed—trimming dead loading waits or speeding up slow scrolls (`playbackRate={1.25–1.75}`).
   - Layer `<FocusBox>` highlights, `CursorPointer`, Roman English callout pills, `StatCard`s, and kinetic intro/transition/outro scenes where emphasis is needed.
4. **Render Standard Final MP4:**
   ```bash
   python scripts/render_fast.py \
     --workspace "<External_Workspace>/<Project_Name>" \
     --mode final \
     --export "<Project_Dir>/3. Export/<Project_Name>_Final.mp4"
   ```
