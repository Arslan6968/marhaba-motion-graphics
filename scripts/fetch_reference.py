"""Download reference videos into 2. Reference/, extract frame-by-frame stamped sheets, and build DNA JSON."""

import argparse
import colorsys
import json
import math
import re
import shutil
import statistics
import struct
import subprocess
import sys
import tempfile
from collections import Counter
from pathlib import Path

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def check_tool(name: str) -> str:
    """Return path to executable or exit with a clear message."""
    path = shutil.which(name)
    if not path:
        print(f"Error: '{name}' is not installed or not in PATH.", file=sys.stderr)
        sys.exit(1)
    return path


def download_reference(url: str, out_dir: Path) -> Path:
    """Download reference video via yt-dlp into out_dir."""
    yt_dlp = check_tool("yt-dlp")
    out_dir.mkdir(parents=True, exist_ok=True)
    output_tpl = str(out_dir / "%(title).60s_%(id)s.%(ext)s")
    cmd = [
        yt_dlp,
        "-f",
        "bv*[height<=1080]+ba/b[height<=1080]/b",
        "--merge-output-format",
        "mp4",
        "-o",
        output_tpl,
        "--print",
        "after_move:filepath",
        url,
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)
        sys.exit(proc.returncode)
    downloaded = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    if not downloaded:
        print("Error: yt-dlp finished but did not report output file path.", file=sys.stderr)
        sys.exit(1)
    return Path(downloaded[-1])


def probe_video(video_path: Path) -> dict:
    """Return width, height, fps, and duration_sec via ffprobe."""
    ffprobe = check_tool("ffprobe")
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height,r_frame_rate:format=duration",
            "-of",
            "json",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    info = {"width": 0, "height": 0, "fps": 30.0, "duration_sec": 10.0}
    if proc.returncode == 0 and proc.stdout.strip():
        data = json.loads(proc.stdout)
        streams = data.get("streams") or [{}]
        info["width"] = int(streams[0].get("width", 0) or 0)
        info["height"] = int(streams[0].get("height", 0) or 0)
        rate = streams[0].get("r_frame_rate", "30/1")
        if "/" in rate:
            n, d = rate.split("/", 1)
            if float(d) > 0:
                info["fps"] = round(float(n) / float(d), 2)
        dur = data.get("format", {}).get("duration")
        if dur:
            info["duration_sec"] = round(float(dur), 3)
    return info


def extract_keyframes(video_path: Path, out_dir: Path, duration: float, cols: int = 4, rows: int = 3) -> Path:
    """Extract evenly spaced frames into an overview contact sheet."""
    ffmpeg = check_tool("ffmpeg")
    total_frames = max(1, cols * rows)
    fps_filter = max(total_frames / max(duration, 1.0), 0.1)

    grid_path = out_dir / f"{video_path.stem}_keyframes.jpg"
    vf = f"fps={fps_filter:.4f},scale=480:-1,tile={cols}x{rows}"
    cmd = [ffmpeg, "-y", "-i", str(video_path), "-vf", vf, "-frames:v", "1", str(grid_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        print(proc.stderr, file=sys.stderr)
        sys.exit(proc.returncode)
    return grid_path


def build_stamped_sheets(
    video_path: Path,
    out_dir: Path,
    duration: float,
    video_fps: float,
    sample_fps: float = 2.0,
    max_samples: int = 36,
) -> tuple[list[str], dict]:
    """Extract sequential frames stamped with frame/time and compute motion intensity."""
    try:
        from PIL import Image, ImageChops, ImageDraw, ImageFont  # type: ignore
    except ImportError:
        return [], {}

    ffmpeg = check_tool("ffmpeg")
    effective_fps = min(sample_fps, max(0.5, max_samples / max(duration, 0.5)))

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-i",
                str(video_path),
                "-vf",
                f"fps={effective_fps:.4f},scale=560:-1",
                str(tmp_dir / "f_%04d.png"),
            ],
            capture_output=True,
            check=False,
        )
        frame_files = sorted(tmp_dir.glob("f_*.png"))
        if not frame_files:
            return [], {}

        font = ImageFont.load_default()
        stamped_imgs = []
        motion_deltas: list[dict] = []
        prev_small = None

        for idx, fp in enumerate(frame_files):
            t_sec = round(idx / effective_fps, 2)
            frame_num = round(t_sec * video_fps)
            with Image.open(fp) as im:
                rgb = im.convert("RGB")
                small = rgb.resize((96, 54))
                if prev_small is not None:
                    diff = ImageChops.difference(small, prev_small)
                    px = list(diff.get_flattened_data() if hasattr(diff, "get_flattened_data") else diff.getdata())
                    delta = sum(sum(c) for c in px) / (len(px) * 3.0 * 255.0)
                    motion_deltas.append({"time_sec": t_sec, "delta": round(delta, 4)})
                prev_small = small

                draw = ImageDraw.Draw(rgb)
                label = f"F{frame_num:04d} | {t_sec:.2f}s"
                draw.rectangle([6, 6, 150, 26], fill=(11, 14, 20))
                draw.text((12, 10), label, fill=(248, 250, 252), font=font)
                stamped_imgs.append(rgb)

        sheets: list[str] = []
        cols, rows = 3, 4
        per_sheet = cols * rows
        w, h = stamped_imgs[0].size
        for s_idx in range(0, len(stamped_imgs), per_sheet):
            batch = stamped_imgs[s_idx : s_idx + per_sheet]
            sheet_rows = (len(batch) + cols - 1) // cols
            canvas = Image.new("RGB", (w * cols, h * sheet_rows), (11, 14, 20))
            for i, tile in enumerate(batch):
                cx = (i % cols) * w
                cy = (i // cols) * h
                canvas.paste(tile, (cx, cy))
            sheet_path = out_dir / f"{video_path.stem}_seq_{s_idx // per_sheet + 1:02d}.jpg"
            canvas.save(sheet_path, quality=88)
            sheets.append(str(sheet_path))

        avg_delta = round(statistics.mean(d["delta"] for d in motion_deltas), 4) if motion_deltas else 0.0
        peak = max(motion_deltas, key=lambda d: d["delta"]) if motion_deltas else {"time_sec": 0.0, "delta": 0.0}
        pacing_style = "high_kinetic" if avg_delta > 0.08 else ("moderate" if avg_delta > 0.025 else "calm")
        motion_profile = {
            "avg_motion_delta": avg_delta,
            "peak_motion_sec": peak["time_sec"],
            "peak_motion_delta": peak["delta"],
            "pacing_style": pacing_style,
        }
        return sheets, motion_profile


def build_motion_burst(video_path: Path, out_dir: Path, start_sec: float, video_fps: float, idx: int = 1) -> str | None:
    """Capture an 8fps micro-burst strip (12 frames = 1.5s) to inspect exact animation easing."""
    try:
        from PIL import Image, ImageDraw, ImageFont  # type: ignore
    except ImportError:
        return None

    ffmpeg = check_tool("ffmpeg")
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-ss",
                f"{max(0.0, start_sec):.2f}",
                "-t",
                "1.5",
                "-i",
                str(video_path),
                "-vf",
                "fps=8,scale=480:-1",
                str(tmp_dir / "b_%03d.png"),
            ],
            capture_output=True,
            check=False,
        )
        files = sorted(tmp_dir.glob("b_*.png"))[:12]
        if not files:
            return None

        font = ImageFont.load_default()
        tiles = []
        for i, fp in enumerate(files):
            t = round(start_sec + i / 8.0, 2)
            fnum = round(t * video_fps)
            with Image.open(fp) as im:
                rgb = im.convert("RGB")
                draw = ImageDraw.Draw(rgb)
                draw.rectangle([6, 6, 150, 26], fill=(11, 14, 20))
                draw.text((12, 10), f"F{fnum:04d} | {t:.2f}s", fill=(34, 211, 238), font=font)
                tiles.append(rgb)

        w, h = tiles[0].size
        cols = 4
        rows = (len(tiles) + cols - 1) // cols
        canvas = Image.new("RGB", (w * cols, h * rows), (11, 14, 20))
        for i, tile in enumerate(tiles):
            canvas.paste(tile, ((i % cols) * w, (i // cols) * h))
        burst_path = out_dir / f"{video_path.stem}_burst_{idx:02d}.jpg"
        canvas.save(burst_path, quality=88)
        return str(burst_path)


def detect_audio_rhythm(video_path: Path, duration: float) -> dict:
    """Measure audio energy hit/SFX density in the reference video."""
    ffprobe = check_tool("ffprobe")
    has_a = subprocess.run(
        [ffprobe, "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(video_path)],
        capture_output=True,
        text=True,
        check=False,
    ).stdout.strip()
    if not has_a:
        return {"has_audio": False, "hit_count": 0, "hits_per_sec": 0.0, "sfx_density": "none"}

    ffmpeg = check_tool("ffmpeg")
    sr = 8000
    win_sec = 0.25
    raw = subprocess.run(
        [ffmpeg, "-i", str(video_path), "-vn", "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
        capture_output=True,
        check=False,
    ).stdout
    spw = int(sr * win_sec)
    bpw = spw * 2
    if len(raw) < bpw:
        return {"has_audio": True, "hit_count": 0, "hits_per_sec": 0.0, "sfx_density": "sparse"}

    dbs = []
    for off in range(0, len(raw) - bpw + 1, bpw):
        vals = struct.unpack(f"<{spw}h", raw[off : off + bpw])
        rms = math.sqrt(sum(v * v for v in vals) / spw)
        dbs.append(20.0 * math.log10(max(rms, 1.0) / 32768.0))
    active = [d for d in dbs if d > -45.0]
    if not active:
        return {"has_audio": True, "hit_count": 0, "hits_per_sec": 0.0, "sfx_density": "sparse"}

    med = statistics.median(active)
    hits = sum(1 for i, d in enumerate(dbs) if d >= med + 3.0 and (i == 0 or dbs[i - 1] < med + 3.0))
    hps = round(hits / max(duration, 1.0), 2)
    density = "punchy" if hps >= 0.45 else ("moderate" if hps >= 0.2 else "sparse")
    return {"has_audio": True, "hit_count": hits, "hits_per_sec": hps, "sfx_density": density}


def extract_palette_and_grading(image_path: Path, num_colors: int = 6) -> tuple[list[str], dict]:
    """Quantize keyframe sheet for dominant hex colors and compute color grading telemetry."""
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        return [], {}

    with Image.open(image_path) as img:
        small = img.convert("RGB").resize((240, 180))
        quantized = small.quantize(colors=num_colors, method=Image.Quantize.MEDIANCUT)
        palette = quantized.getpalette() or []
        counts = sorted(quantized.getcolors() or [], reverse=True)
        hex_colors = []
        for _, color_idx in counts[:num_colors]:
            base = color_idx * 3
            if base + 2 < len(palette):
                r, g, b = palette[base], palette[base + 1], palette[base + 2]
                hex_colors.append(f"#{r:02X}{g:02X}{b:02X}")

        pixels = list(small.get_flattened_data() if hasattr(small, "get_flattened_data") else small.getdata())
        lumas, sats = [], []
        shadows, midtones, highlights = Counter(), Counter(), Counter()

        for r, g, b in pixels:
            luma = 0.2126 * r + 0.7152 * g + 0.0722 * b
            lumas.append(luma)
            _, s, _ = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
            sats.append(s)
            q_hex = f"#{(r // 16) * 16:02X}{(g // 16) * 16:02X}{(b // 16) * 16:02X}"
            if luma < 70:
                shadows[q_hex] += 1
            elif luma <= 185:
                midtones[q_hex] += 1
            else:
                highlights[q_hex] += 1

        mean_luma = round(statistics.mean(lumas), 1)
        contrast_std = round(statistics.pstdev(lumas), 1)
        mean_sat = round(statistics.mean(sats), 3)
        grading = {
            "polarity": "dark_mode" if mean_luma < 110 else "light_mode",
            "mean_luma_0_255": mean_luma,
            "contrast_std": contrast_std,
            "mean_saturation": mean_sat,
            "saturation_style": "vibrant" if mean_sat > 0.42 else ("balanced" if mean_sat > 0.20 else "muted_matte"),
            "shadows_hex": [c for c, _ in shadows.most_common(3)],
            "midtones_hex": [c for c, _ in midtones.most_common(3)],
            "highlights_hex": [c for c, _ in highlights.most_common(3)],
        }
        return hex_colors, grading


def detect_scene_pacing(video_path: Path, duration: float, video_fps: float) -> dict:
    """Estimate scene cuts and average shot duration via ffmpeg scene filter."""
    ffmpeg = check_tool("ffmpeg")
    cmd = [
        ffmpeg,
        "-i",
        str(video_path),
        "-vf",
        "select='gt(scene,0.3)',showinfo",
        "-f",
        "null",
        "-",
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    timestamps = [round(float(m.group(1)), 3) for m in re.finditer(r"pts_time:([0-9.]+)", proc.stderr)]
    cuts = len(timestamps)
    cpm = round((cuts / max(duration, 1.0)) * 60.0, 2)
    avg_shot = round(duration / max(cuts + 1, 1), 2)
    return {
        "scene_cuts": cuts,
        "cuts_per_minute": cpm,
        "avg_shot_sec": avg_shot,
        "scene_timestamps": [{"time_sec": t, "frame": round(t * video_fps)} for t in timestamps],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Extract frame-by-frame reference sheets, color grading, and DNA JSON.")
    parser.add_argument("--url", default=None, help="Reference video URL (YouTube, Shorts, Reels, etc.)")
    parser.add_argument("--file", default=None, help="Existing local reference video file")
    parser.add_argument("--out", required=True, help="Target 2. Reference directory")
    parser.add_argument("--sample-fps", type=float, default=2.0, help="Frame sampling rate for sequential strips (default: 2.0)")
    args = parser.parse_args()

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    if args.url:
        video_path = download_reference(args.url, out_dir)
    elif args.file:
        video_path = Path(args.file).resolve()
        if not video_path.exists():
            print(f"Error: File not found: {video_path}", file=sys.stderr)
            sys.exit(1)
    else:
        print("Error: Provide either --url or --file.", file=sys.stderr)
        sys.exit(1)

    meta = probe_video(video_path) if video_path.suffix.lower() not in IMAGE_EXTS else {}
    if video_path.suffix.lower() in IMAGE_EXTS:
        try:
            from PIL import Image  # type: ignore
            with Image.open(video_path) as im:
                w, h = im.size
        except Exception:
            w, h = 0, 0
        palette_hex, color_grading = extract_palette_and_grading(video_path)
        dna = {
            "reference_type": "image",
            "source_image": str(video_path),
            "dimensions": {"width": w, "height": h},
            "palette_hex": palette_hex,
            "color_grading": color_grading,
        }
        dna_path = out_dir / f"{video_path.stem}_dna.json"
        dna_path.write_text(json.dumps(dna, indent=2), encoding="utf-8")
        print(f"Image: {video_path}")
        print(f"Reference DNA: {dna_path}")
        return

    grid_path = extract_keyframes(video_path, out_dir, meta["duration_sec"])
    seq_sheets, motion_profile = build_stamped_sheets(
        video_path, out_dir, meta["duration_sec"], meta["fps"], sample_fps=args.sample_fps
    )
    pacing = detect_scene_pacing(video_path, meta["duration_sec"], meta["fps"])
    audio_rhythm = detect_audio_rhythm(video_path, meta["duration_sec"])

    candidates = [0.0]
    for st in pacing.get("scene_timestamps", [])[:3]:
        candidates.append(max(0.0, st["time_sec"] - 0.3))
    if motion_profile.get("peak_motion_sec"):
        candidates.append(max(0.0, motion_profile["peak_motion_sec"] - 0.4))
    burst_starts: list[float] = []
    for c in candidates:
        if all(abs(c - b) >= 1.5 for b in burst_starts) and c < meta["duration_sec"]:
            burst_starts.append(c)
        if len(burst_starts) >= 3:
            break

    burst_sheets = [p for i, bs in enumerate(burst_starts, start=1) if (p := build_motion_burst(video_path, out_dir, bs, meta["fps"], idx=i))]
    palette_hex, color_grading = extract_palette_and_grading(grid_path)

    dna = {
        "reference_type": "video",
        "source_video": str(video_path),
        "keyframes_image": str(grid_path),
        "sequential_sheets": seq_sheets,
        "motion_burst_sheets": burst_sheets,
        "dimensions": meta,
        "palette_hex": palette_hex,
        "color_grading": color_grading,
        "pacing": pacing,
        "motion_profile": motion_profile,
        "audio_rhythm": audio_rhythm,
    }
    dna_path = out_dir / f"{video_path.stem}_dna.json"
    dna_path.write_text(json.dumps(dna, indent=2), encoding="utf-8")

    print(f"Video: {video_path}")
    print(f"Keyframes: {grid_path}")
    print(f"Sequential Sheets: {len(seq_sheets)}")
    print(f"Motion Bursts: {len(burst_sheets)}")
    print(f"Reference DNA: {dna_path}")


if __name__ == "__main__":
    main()
