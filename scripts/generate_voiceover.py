"""Generate Urdu/Hindi/English voice-overs (.wav) using zero-key edge-tts (primary) or Gemini TTS."""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

DEFAULT_EDGE_VOICES = {
    "ur": "ur-PK-AsadNeural",
    "hi": "hi-IN-MadhurNeural",
    "en": "en-US-AndrewNeural",
}

LOCKED_GEMINI_SPEAKER = "Charon"
LOCKED_GEMINI_STYLE = (
    "Speak in a confident, professional, youthful Pakistani male Urdu YouTube presenter voice "
    "(22-28 years old, clear and crisp Pakistani Urdu accent, natural conversational energy, "
    "steady pacing, warm authority, and zero robotic pauses)."
)


def clean_script_for_tts(raw_text: str) -> str:
    """Strip stage directions, headers, and metadata while keeping spoken copy."""
    lines = []
    for line in raw_text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        if re.match(r"^(Suggested Title|Thumbnail Text|Title|Description|Hook)\s*:", s, re.IGNORECASE):
            continue
        s = re.sub(r"\[[^\]]+\]", "", s).strip()
        if s:
            lines.append(s)
    return "\n".join(lines)


def prepare_for_edge(text: str) -> str:
    """Convert inline pause tags into natural punctuation for edge-tts."""
    out = re.sub(r"<\s*short\s+pause\s*>", ", ", text, flags=re.IGNORECASE)
    out = re.sub(r"<\s*long\s+pause\s*>", "... ", out, flags=re.IGNORECASE)
    return out


def write_pcm_wav(path: Path, audio_bytes: bytes, sample_rate: int = 24000) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if audio_bytes[:4] == b"RIFF":
        path.write_bytes(audio_bytes)
        return
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(audio_bytes)


def generate_with_edge(text: str, voice: str, rate: str, pitch: str, out_wav: Path) -> None:
    """Synthesize speech with zero-key edge-tts and convert to 24kHz mono WAV via ffmpeg."""
    try:
        import edge_tts  # type: ignore
    except ImportError:
        print("Error: 'edge-tts' is not installed. Install with: pip install edge-tts", file=sys.stderr)
        sys.exit(2)

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        print("Error: 'ffmpeg' is required in PATH to convert edge-tts audio to WAV.", file=sys.stderr)
        sys.exit(1)

    edge_text = prepare_for_edge(text)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        tmp_mp3 = Path(tmp) / "edge_raw.mp3"
        edge_tts.Communicate(edge_text, voice, rate=rate, pitch=pitch).save_sync(str(tmp_mp3))
        proc = subprocess.run(
            [ffmpeg, "-y", "-i", str(tmp_mp3), "-ar", "24000", "-ac", "1", "-c:a", "pcm_s16le", str(out_wav)],
            capture_output=True,
            text=True,
            check=False,
        )
        if proc.returncode != 0:
            print(proc.stderr, file=sys.stderr)
            sys.exit(proc.returncode)


def generate_with_gemini(text: str, model: str, speaker: str, style: str, out_wav: Path) -> None:
    """Optional Gemini TTS generation when GEMINI_API_KEY and google-genai are available."""
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set. Use --engine edge for zero-key TTS.", file=sys.stderr)
        sys.exit(2)
    try:
        from google import genai  # type: ignore
        from google.genai import types  # type: ignore
    except ImportError:
        print("Error: google-genai not installed. Use --engine edge or 'pip install google-genai'.", file=sys.stderr)
        sys.exit(2)

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model,
        contents=f"{style}\n\nRead the following script:\n{text}",
        config=types.GenerateContentConfig(
            temperature=0.45,
            response_modalities=["AUDIO"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=speaker))
            ),
        ),
    )
    audio_data = None
    for cand in getattr(response, "candidates", []) or []:
        for part in getattr(cand.content, "parts", []) or []:
            inline = getattr(part, "inline_data", None)
            if inline and getattr(inline, "data", None):
                audio_data = inline.data
                break
        if audio_data:
            break
    if not audio_data:
        print("Error: Gemini TTS response did not contain audio data.", file=sys.stderr)
        sys.exit(1)
    write_pcm_wav(out_wav, audio_data)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Urdu/Hindi/English voice-over (.wav) with edge-tts or Gemini.")
    parser.add_argument("--script", required=True, help="Path to 1. Raw/script.txt")
    parser.add_argument("--out", required=True, help="Target voiceover.wav path (e.g. 1. Raw/voiceover.wav)")
    parser.add_argument("--workspace-public", default=None, help="Optional External_Workspace/public/ dir to copy voiceover.wav")
    parser.add_argument("--tts-out", default=None, help="Optional path for cleaned script_tts.txt")
    parser.add_argument("--engine", default="edge", choices=["edge", "gemini", "auto"], help="TTS engine (default: edge)")
    parser.add_argument("--lang", default="ur", choices=["ur", "hi", "en"], help="Language for default edge-tts voice (default: ur)")
    parser.add_argument("--voice", default=None, help="Override voice ID (e.g. ur-PK-UzmaNeural, hi-IN-SwaraNeural, Charon)")
    parser.add_argument("--rate", default="+0%", help="Speaking rate for edge-tts (default: +0%%)")
    parser.add_argument("--pitch", default="+0Hz", help="Pitch adjustment for edge-tts (default: +0Hz)")
    parser.add_argument("--model", default="gemini-2.5-flash-preview-tts", help="Gemini TTS model (when --engine gemini)")
    parser.add_argument("--style", default=LOCKED_GEMINI_STYLE, help="Style prompt (when --engine gemini)")
    parser.add_argument("--prepare-only", action="store_true", help="Only clean and save script_tts.txt without generating audio")
    args = parser.parse_args()

    script_path = Path(args.script).resolve()
    if not script_path.exists():
        print(f"Error: Script file not found: {script_path}", file=sys.stderr)
        sys.exit(1)

    cleaned = clean_script_for_tts(script_path.read_text(encoding="utf-8"))
    tts_path = Path(args.tts_out).resolve() if args.tts_out else script_path.with_name("script_tts.txt")
    tts_path.parent.mkdir(parents=True, exist_ok=True)
    tts_path.write_text(cleaned, encoding="utf-8")

    if args.prepare_only:
        print(json.dumps({"script_tts": str(tts_path), "status": "prepared"}, indent=2))
        return

    engine = args.engine
    if engine == "auto":
        engine = "gemini" if os.environ.get("GEMINI_API_KEY") else "edge"

    out_wav = Path(args.out).resolve()
    if engine == "edge":
        voice = args.voice or DEFAULT_EDGE_VOICES[args.lang]
        generate_with_edge(cleaned, voice, args.rate, args.pitch, out_wav)
    else:
        voice = args.voice or LOCKED_GEMINI_SPEAKER
        generate_with_gemini(cleaned, args.model, voice, args.style, out_wav)

    copied_to = None
    if args.workspace_public:
        pub_dir = Path(args.workspace_public).resolve()
        pub_dir.mkdir(parents=True, exist_ok=True)
        dest = pub_dir / out_wav.name
        shutil.copy2(out_wav, dest)
        copied_to = str(dest)

    print(
        json.dumps(
            {
                "status": "generated",
                "engine": engine,
                "voice": voice,
                "script_tts": str(tts_path),
                "voiceover_wav": str(out_wav),
                "workspace_public_wav": copied_to,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
