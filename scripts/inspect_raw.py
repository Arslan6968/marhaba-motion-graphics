"""Inspect 1. Raw/ media to classify Raw Video purpose (Case 1 Talking vs Case 2 Screen Recording)."""

import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".avi"}
AUDIO_EXTS = {".wav", ".mp3", ".m4a", ".aac", ".ogg", ".flac"}
SCRIPT_EXTS = {".txt", ".md"}


def check_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        print(f"Error: '{name}' is not installed or not in PATH.", file=sys.stderr)
        sys.exit(1)
    return path


def parse_fps(rate_str: str | None) -> float:
    if not rate_str or "/" not in rate_str:
        try:
            return round(float(rate_str), 2) if rate_str else 30.0
        except ValueError:
            return 30.0
    num_s, den_s = rate_str.split("/", 1)
    num, den = float(num_s), float(den_s)
    return round(num / den, 2) if den > 0 else 30.0


def probe_video(video_path: Path) -> dict:
    """Return video & audio stream metadata via ffprobe."""
    ffprobe = check_tool("ffprobe")
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type,codec_name,width,height,r_frame_rate:format=duration",
            "-of",
            "json",
            str(video_path),
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    data = json.loads(proc.stdout)
    streams = data.get("streams", [])
    v_streams = [s for s in streams if s.get("codec_type") == "video"]
    a_streams = [s for s in streams if s.get("codec_type") == "audio"]
    dur = round(float(data.get("format", {}).get("duration", 0) or 0), 3)

    v = v_streams[0] if v_streams else {}
    a = a_streams[0] if a_streams else {}
    return {
        "file": str(video_path),
        "filename": video_path.name,
        "width": int(v.get("width", 0) or 0),
        "height": int(v.get("height", 0) or 0),
        "fps": parse_fps(v.get("r_frame_rate")),
        "duration_sec": dur,
        "has_audio": len(a_streams) > 0,
        "audio_codec": a.get("codec_name"),
    }


def measure_active_audio_ratio(video_path: Path, duration: float) -> float:
    """Return fraction of duration with non-silent audio (0.0 to 1.0)."""
    if duration <= 0:
        return 0.0
    ffmpeg = check_tool("ffmpeg")
    proc = subprocess.run(
        [ffmpeg, "-i", str(video_path), "-vn", "-af", "silencedetect=noise=-35dB:d=0.4", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    silent_sec = 0.0
    for m in re.finditer(r"silence_duration:\s*([0-9.]+)", proc.stderr):
        silent_sec += float(m.group(1))
    # If whole file is silent and ffmpeg didn't close silence_end, check if silence_start == 0
    if silent_sec == 0.0 and "silence_start:" in proc.stderr and "silence_end:" not in proc.stderr:
        return 0.0
    active = max(0.0, duration - silent_sec)
    return round(min(1.0, active / duration), 3)


def detect_scene_timestamps(video_path: Path, fps: float, threshold: float = 0.22) -> list[dict]:
    """Detect visual/UI change timestamps in a raw video for timeline alignment."""
    ffmpeg = check_tool("ffmpeg")
    proc = subprocess.run(
        [ffmpeg, "-i", str(video_path), "-vf", f"select='gt(scene,{threshold})',showinfo", "-f", "null", "-"],
        capture_output=True,
        text=True,
        check=False,
    )
    events = []
    for m in re.finditer(r"pts_time:([0-9.]+)", proc.stderr):
        t = round(float(m.group(1)), 3)
        events.append({"time_sec": t, "frame": round(t * fps)})
    return events


def classify_purpose(
    videos: list[dict],
    has_voiceover: bool,
    has_script: bool,
) -> tuple[str, str, str]:
    """Return (detected_case, recommended_init_mode, rationale)."""
    if not videos:
        if has_voiceover:
            return "standard_voiceover", "voiceover", "No raw video found; separate voice-over audio present."
        if has_script:
            return "standard_script", "script", "No raw video found; text script present."
        return "needs_input", "topic", "No raw video, voice-over, or script found in 1. Raw/."

    primary = videos[0]
    active_ratio = primary.get("active_audio_ratio", 0.0)
    has_audio = primary.get("has_audio", False)

    if has_voiceover:
        return (
            "case_2_screen_recording_narration",
            "screen_recording",
            "Separate voice-over found alongside raw video; use voice-over as master timeline and sync raw footage.",
        )

    if not has_audio or active_ratio < 0.25:
        if has_script:
            return (
                "case_2_screen_recording_narration",
                "screen_recording",
                "Silent/low-audio raw video paired with script; manage screen-recording timeline to script/TTS beats.",
            )
        return (
            "needs_script_or_vo",
            "screen_recording",
            "Raw video has no/minimal speech audio and no script or voice-over was found. Ask user for topic/script or offer to draft one.",
        )

    if has_script:
        return (
            "case_1_talking_video",
            "raw_video",
            "Raw video has active speech audio and a script file is also present; use spoken audio + script context for topic-driven overlays.",
        )

    return (
        "case_1_talking_video",
        "raw_video",
        "Raw video has active speech audio; listen to audio, extract spoken topics, and add motion-graphic overlays at cue points.",
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Analyze 1. Raw/ contents and classify Raw Video purpose (Case 1 vs Case 2).")
    parser.add_argument("--raw-dir", required=True, help="Path to project's 1. Raw/ folder")
    parser.add_argument("--out", default=None, help="Optional output JSON path (e.g. <External_Workspace>/raw_analysis.json)")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir).resolve()
    if not raw_dir.exists():
        print(f"Error: Raw directory not found: {raw_dir}", file=sys.stderr)
        sys.exit(1)

    video_files: list[Path] = []
    audio_files: list[Path] = []
    script_files: list[Path] = []

    for item in sorted(raw_dir.iterdir()):
        if not item.is_file():
            continue
        ext = item.suffix.lower()
        if ext in VIDEO_EXTS:
            video_files.append(item)
        elif ext in AUDIO_EXTS:
            audio_files.append(item)
        elif ext in SCRIPT_EXTS:
            script_files.append(item)

    videos_info = []
    for vf in video_files:
        info = probe_video(vf)
        info["active_audio_ratio"] = measure_active_audio_ratio(vf, info["duration_sec"]) if info["has_audio"] else 0.0
        info["scene_timestamps"] = detect_scene_timestamps(vf, info["fps"])
        videos_info.append(info)

    detected_case, recommended_mode, rationale = classify_purpose(
        videos_info,
        has_voiceover=len(audio_files) > 0,
        has_script=len(script_files) > 0,
    )

    payload = {
        "raw_dir": str(raw_dir),
        "detected_case": detected_case,
        "recommended_mode": recommended_mode,
        "rationale": rationale,
        "videos": videos_info,
        "audio_files": [str(p) for p in audio_files],
        "script_files": [str(p) for p in script_files],
    }

    output_json = json.dumps(payload, indent=2)
    if args.out:
        out_path = Path(args.out).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(output_json, encoding="utf-8")
        print(f"Saved raw analysis to {out_path}")
    else:
        print(output_json)


if __name__ == "__main__":
    main()
