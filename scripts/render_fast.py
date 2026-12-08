"""Fast, 8 GB RAM-safe Remotion renderer, Raw-Video FFmpeg compositor, and ffprobe verifier."""

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def check_tool(name: str) -> str:
    path = shutil.which(name)
    if not path:
        print(f"Error: '{name}' is not installed or not in PATH.", file=sys.stderr)
        sys.exit(1)
    return path


def default_concurrency() -> int:
    """Choose a RAM-safe concurrency between 2 and 4."""
    cpus = os.cpu_count() or 4
    return min(4, max(2, cpus // 2))


def has_audio_stream(media_path: Path) -> bool:
    ffprobe = check_tool("ffprobe")
    proc = subprocess.run(
        [ffprobe, "-v", "error", "-select_streams", "a", "-show_entries", "stream=index", "-of", "csv=p=0", str(media_path)],
        capture_output=True,
        text=True,
        check=False,
    )
    return bool(proc.stdout.strip())


def run_cmd(cmd: list[str], cwd: Path | None = None) -> None:
    print("Running:", " ".join(cmd))
    proc = subprocess.run(cmd, cwd=str(cwd) if cwd else None, check=False)
    if proc.returncode != 0:
        sys.exit(proc.returncode)


def verify_output(video_path: Path) -> dict:
    """Verify rendered MP4 via ffprobe and return stream summary."""
    ffprobe = check_tool("ffprobe")
    proc = subprocess.run(
        [
            ffprobe,
            "-v",
            "error",
            "-show_entries",
            "stream=codec_type,codec_name,width,height:format=duration",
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
    summary = {
        "file": str(video_path),
        "duration_sec": round(float(data.get("format", {}).get("duration", 0) or 0), 3),
        "width": v_streams[0].get("width") if v_streams else 0,
        "height": v_streams[0].get("height") if v_streams else 0,
        "video_codec": v_streams[0].get("codec_name") if v_streams else None,
        "has_audio": len(a_streams) > 0,
    }
    print("Verified:", json.dumps(summary, indent=2))
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Fast Remotion render + optional Raw Video FFmpeg overlay composite.")
    parser.add_argument("--workspace", required=True, help="External Remotion workspace directory")
    parser.add_argument("--comp", default="MainComp", help="Remotion composition ID (default: MainComp)")
    parser.add_argument("--mode", default="final", choices=["draft", "final"], help="Render quality preset")
    parser.add_argument("--concurrency", type=int, default=default_concurrency(), help="Remotion render concurrency")
    parser.add_argument("--raw-video", default=None, help="Optional raw video path for fast transparent overlay composite")
    parser.add_argument("--export", default=None, help="Optional final export path in 3. Export/")
    args = parser.parse_args()

    npx = check_tool("npx")
    workspace = Path(args.workspace).resolve()
    out_dir = workspace / "out"
    out_dir.mkdir(parents=True, exist_ok=True)
    final_mp4 = out_dir / ("draft.mp4" if args.mode == "draft" else "final.mp4")

    if args.raw_video:
        raw_path = Path(args.raw_video).resolve()
        if not raw_path.exists():
            print(f"Error: Raw video not found: {raw_path}", file=sys.stderr)
            sys.exit(1)
        ffmpeg = check_tool("ffmpeg")
        overlay_webm = out_dir / "overlay.webm"
        remotion_cmd = [
            npx,
            "remotion",
            "render",
            "src/index.ts",
            args.comp,
            str(overlay_webm),
            "--codec=vp9",
            "--pixel-format=yuva420p",
            "--image-format=png",
            f"--concurrency={args.concurrency}",
        ]
        if args.mode == "draft":
            remotion_cmd.append("--scale=0.5")
        run_cmd(remotion_cmd, cwd=workspace)

        preset = "ultrafast" if args.mode == "draft" else "veryfast"
        crf = "28" if args.mode == "draft" else "20"
        raw_has_audio = has_audio_stream(raw_path)
        overlay_has_audio = has_audio_stream(overlay_webm)

        ffmpeg_cmd = [
            ffmpeg,
            "-y",
            "-i",
            str(raw_path),
            "-c:v",
            "libvpx-vp9",
            "-i",
            str(overlay_webm),
        ]
        if raw_has_audio and overlay_has_audio:
            ffmpeg_cmd += [
                "-filter_complex",
                "[0:v][1:v]overlay=0:0:shortest=1[vout];[0:a]volume=1.0[a0];[1:a]volume=0.9[a1];[a0][a1]amix=inputs=2:duration=first:normalize=0[aout]",
                "-map",
                "[vout]",
                "-map",
                "[aout]",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
            ]
        elif raw_has_audio:
            ffmpeg_cmd += [
                "-filter_complex",
                "[0:v][1:v]overlay=0:0:shortest=1[vout]",
                "-map",
                "[vout]",
                "-map",
                "0:a",
                "-c:a",
                "copy",
            ]
        elif overlay_has_audio:
            ffmpeg_cmd += [
                "-filter_complex",
                "[0:v][1:v]overlay=0:0:shortest=1[vout]",
                "-map",
                "[vout]",
                "-map",
                "1:a",
                "-c:a",
                "aac",
                "-b:a",
                "192k",
            ]
        else:
            ffmpeg_cmd += [
                "-filter_complex",
                "[0:v][1:v]overlay=0:0:shortest=1[vout]",
                "-map",
                "[vout]",
                "-an",
            ]

        ffmpeg_cmd += [
            "-c:v",
            "libx264",
            "-preset",
            preset,
            "-crf",
            crf,
            str(final_mp4),
        ]
        run_cmd(ffmpeg_cmd)
    else:
        preset = "ultrafast" if args.mode == "draft" else "veryfast"
        crf = "28" if args.mode == "draft" else "20"
        jpeg_q = "75" if args.mode == "draft" else "85"
        remotion_cmd = [
            npx,
            "remotion",
            "render",
            "src/index.ts",
            args.comp,
            str(final_mp4),
            "--codec=h264",
            f"--x264-preset={preset}",
            f"--crf={crf}",
            f"--jpeg-quality={jpeg_q}",
            f"--concurrency={args.concurrency}",
        ]
        if args.mode == "draft":
            remotion_cmd.append("--scale=0.5")
        run_cmd(remotion_cmd, cwd=workspace)

    verify_output(final_mp4)
    if args.export:
        export_path = Path(args.export).resolve()
        export_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(final_mp4, export_path)
        print(f"Delivered final video to {export_path}")


if __name__ == "__main__":
    main()
