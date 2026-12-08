"""Record live website screen recordings (.mp4) or full-page captures (.png) per scene."""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def check_ffmpeg() -> str:
    path = shutil.which("ffmpeg")
    if not path:
        print("Error: 'ffmpeg' is not installed or not in PATH.", file=sys.stderr)
        sys.exit(1)
    return path


def launch_browser(pw):
    """Launch system Chrome, Edge, or Playwright Chromium without extra downloads when possible."""
    for channel in ("chrome", "msedge", None):
        try:
            kwargs = {"headless": True}
            if channel:
                kwargs["channel"] = channel
            return pw.chromium.launch(**kwargs)
        except Exception:
            continue
    raise RuntimeError("No Chromium/Chrome/Edge browser could be launched. Run 'playwright install chromium'.")


def run_actions(page, actions: list[dict], default_scroll_px: int, duration_sec: float) -> None:
    """Execute declarative scene actions or a smooth default scroll."""
    if not actions:
        steps = max(1, int(duration_sec * 15))
        step_px = default_scroll_px / steps if default_scroll_px > 0 else 0
        time.sleep(0.6)
        for _ in range(steps):
            if step_px:
                page.evaluate(f"window.scrollBy(0, {step_px:.2f})")
            time.sleep(max(0.03, (duration_sec - 0.6) / steps))
        return

    for act in actions:
        kind = act.get("type", "wait")
        if kind == "wait":
            time.sleep(float(act.get("sec", 1.0)))
        elif kind == "scroll":
            dy = float(act.get("y", 400))
            steps = max(1, int(float(act.get("sec", 1.0)) * 20))
            for _ in range(steps):
                page.evaluate(f"window.scrollBy(0, {dy / steps:.2f})")
                time.sleep(float(act.get("sec", 1.0)) / steps)
        elif kind == "click":
            selector = act.get("selector")
            if selector:
                page.locator(selector).first.click(timeout=5000)
        elif kind == "hover":
            selector = act.get("selector")
            if selector:
                page.locator(selector).first.hover(timeout=5000)
        elif kind == "type":
            selector = act.get("selector")
            text = act.get("text", "")
            if selector:
                page.locator(selector).first.fill(text, timeout=5000)


def main() -> None:
    parser = argparse.ArgumentParser(description="Capture automated screen recordings (.mp4) or full-page PNGs for Remotion scenes.")
    parser.add_argument("--url", required=True, help="Target webpage or local URL to record")
    parser.add_argument("--out", required=True, help="Output directory (e.g. <External_Workspace>/public/assets)")
    parser.add_argument("--name", required=True, help="Output filename stem (e.g. scene02_demo)")
    parser.add_argument("--mode", default="video", choices=["video", "fullpage"], help="Capture real .mp4 video or full-page .png for ScreenDemo")
    parser.add_argument("--width", type=int, default=1280, help="Viewport width (default: 1280)")
    parser.add_argument("--height", type=int, default=720, help="Viewport height (default: 720)")
    parser.add_argument("--duration", type=float, default=4.0, help="Default recording duration in seconds (default: 4.0)")
    parser.add_argument("--scroll-px", type=int, default=900, help="Default smooth scroll distance in px (default: 900)")
    parser.add_argument("--actions", default=None, help="Optional JSON string or path of actions: [{type, ...}]")
    args = parser.parse_args()

    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError:
        print(
            "Error: 'playwright' Python package is not installed.\n"
            "Install with: pip install playwright\n"
            "Alternatively, capture a screenshot with the browser subagent and animate it with <ScreenDemo>.",
            file=sys.stderr,
        )
        sys.exit(2)

    actions: list[dict] = []
    if args.actions:
        p = Path(args.actions)
        actions = json.loads(p.read_text(encoding="utf-8")) if p.exists() else json.loads(args.actions)

    out_dir = Path(args.out).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    safe_name = "_".join(args.name.strip().split())

    with sync_playwright() as pw:
        browser = launch_browser(pw)
        if args.mode == "fullpage":
            context = browser.new_context(viewport={"width": args.width, "height": args.height}, device_scale_factor=2)
            page = context.new_page()
            page.goto(args.url, wait_until="networkidle", timeout=30000)
            time.sleep(0.8)
            out_file = out_dir / f"{safe_name}.png"
            page.screenshot(path=str(out_file), full_page=True)
            context.close()
            browser.close()
            print(json.dumps({"path": str(out_file), "static_file": f"assets/{out_file.name}", "media_type": "image"}, indent=2))
            return

        ffmpeg = check_ffmpeg()
        with tempfile.TemporaryDirectory() as tmp_dir:
            context = browser.new_context(
                viewport={"width": args.width, "height": args.height},
                record_video_dir=tmp_dir,
                record_video_size={"width": args.width, "height": args.height},
            )
            page = context.new_page()
            page.goto(args.url, wait_until="networkidle", timeout=30000)
            run_actions(page, actions, args.scroll_px, args.duration)
            video_obj = page.video
            context.close()
            browser.close()

            raw_webm = Path(video_obj.path())
            out_file = out_dir / f"{safe_name}.mp4"
            subprocess.run(
                [ffmpeg, "-y", "-i", str(raw_webm), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-an", str(out_file)],
                capture_output=True,
                check=True,
            )
            print(json.dumps({"path": str(out_file), "static_file": f"assets/{out_file.name}", "media_type": "video"}, indent=2))


if __name__ == "__main__":
    main()
