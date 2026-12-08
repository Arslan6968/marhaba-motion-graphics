"""Record live website screen recordings (.mp4), full-page captures (.png), or targeted UI element screenshots."""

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


def dismiss_common_popups(page) -> None:
    """Best-effort dismissal of cookie banners/consent overlays for cleaner screenshots."""
    selectors = [
        "button:has-text('Accept all')",
        "button:has-text('Accept All')",
        "button:has-text('Reject all')",
        "button:has-text('I agree')",
        "button[aria-label='Close']",
    ]
    for sel in selectors:
        try:
            loc = page.locator(sel).first
            if loc.is_visible(timeout=400):
                loc.click(timeout=800)
                time.sleep(0.3)
                break
        except Exception:
            continue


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
    parser = argparse.ArgumentParser(description="Capture screen recordings (.mp4), full-page PNGs, or targeted element screenshots.")
    parser.add_argument("--url", required=True, help="Target webpage or local URL")
    parser.add_argument("--out", required=True, help="Output directory (e.g. <External_Workspace>/public/assets)")
    parser.add_argument("--name", required=True, help="Output filename stem (e.g. channel_header)")
    parser.add_argument(
        "--mode",
        default="video",
        choices=["video", "fullpage", "element", "viewport"],
        help="Capture .mp4 video, full-page PNG, targeted element PNG, or clean viewport PNG",
    )
    parser.add_argument("--selector", default=None, help="CSS selector for --mode element (e.g. '#channel-header')")
    parser.add_argument("--clip", default=None, help="Optional crop box x,y,w,h for viewport/element capture")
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
            "Install with: pip install playwright && playwright install ffmpeg",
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
        if args.mode in ("fullpage", "element", "viewport"):
            context = browser.new_context(viewport={"width": args.width, "height": args.height}, device_scale_factor=2)
            page = context.new_page()
            page.goto(args.url, wait_until="networkidle", timeout=30000)
            dismiss_common_popups(page)
            time.sleep(0.8)
            out_file = out_dir / f"{safe_name}.png"

            if args.mode == "element":
                if args.selector:
                    loc = page.locator(args.selector).first
                    loc.scroll_into_view_if_needed(timeout=5000)
                    time.sleep(0.3)
                    loc.screenshot(path=str(out_file))
                elif args.clip:
                    cx, cy, cw, ch = [float(v.strip()) for v in args.clip.split(",")]
                    page.screenshot(path=str(out_file), clip={"x": cx, "y": cy, "width": cw, "height": ch})
                else:
                    print("Error: --mode element requires --selector or --clip x,y,w,h.", file=sys.stderr)
                    sys.exit(1)
            elif args.mode == "viewport":
                clip_obj = None
                if args.clip:
                    cx, cy, cw, ch = [float(v.strip()) for v in args.clip.split(",")]
                    clip_obj = {"x": cx, "y": cy, "width": cw, "height": ch}
                page.screenshot(path=str(out_file), clip=clip_obj)
            else:
                page.screenshot(path=str(out_file), full_page=True)

            w, h = 0, 0
            try:
                from PIL import Image  # type: ignore
                with Image.open(out_file) as im:
                    w, h = im.size
            except Exception:
                pass
            context.close()
            browser.close()
            print(json.dumps({"path": str(out_file), "static_file": f"assets/{out_file.name}", "media_type": "image", "width": w, "height": h}, indent=2))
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
            dismiss_common_popups(page)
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
