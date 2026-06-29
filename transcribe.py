#!/usr/bin/env python3
"""
whisper-local — Local audio/video-to-transcript CLI tool powered by OpenAI Whisper.

Usage:
  # Drag & drop one or more files onto this script (or pass as args):
  python transcribe.py video1.mp4 recording.m4a

  # Interactive mode (no args):
  python transcribe.py
  Then drag/drop or paste file paths, one per line. Type 'q' to quit.

Supported formats: .mp4, .m4a, .mp3, .wav, .webm, .ogg, .flac

Options:
  --model   Whisper model size: tiny, base, small, medium, large (default: medium)
  --output  Output directory for transcripts (default: same folder as input)
  --format  Output format: txt, srt, vtt, json, all (default: txt)
"""

from __future__ import annotations

import argparse
import os
import sys
import time
import glob

def check_dependencies():
    """Check that required packages are installed and give helpful errors."""
    missing = []
    try:
        import whisper  # noqa: F401
    except ImportError:
        missing.append("openai-whisper")
    try:
        import torch  # noqa: F401
    except ImportError:
        missing.append("torch")

    if missing:
        print("\n❌  Missing dependencies: " + ", ".join(missing))
        print("\nRun the setup script first:")
        print("  pip install -r requirements.txt")
        print("\nOr install manually:")
        print("  pip install openai-whisper torch")
        sys.exit(1)


def format_timestamp(seconds: float, fmt: str = "srt") -> str:
    """Convert seconds to SRT or VTT timestamp format."""
    hrs = int(seconds // 3600)
    mins = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    ms = int((seconds - int(seconds)) * 1000)
    if fmt == "vtt":
        return f"{hrs:02d}:{mins:02d}:{secs:02d}.{ms:03d}"
    return f"{hrs:02d}:{mins:02d}:{secs:02d},{ms:03d}"


def write_txt(result, output_path):
    """Write plain text transcript."""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(result["text"].strip())
    return output_path


def write_srt(result, output_path):
    """Write SRT subtitle file."""
    with open(output_path, "w", encoding="utf-8") as f:
        for i, seg in enumerate(result["segments"], 1):
            start = format_timestamp(seg["start"], "srt")
            end = format_timestamp(seg["end"], "srt")
            text = seg["text"].strip()
            f.write(f"{i}\n{start} --> {end}\n{text}\n\n")
    return output_path


def write_vtt(result, output_path):
    """Write WebVTT subtitle file."""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("WEBVTT\n\n")
        for i, seg in enumerate(result["segments"], 1):
            start = format_timestamp(seg["start"], "vtt")
            end = format_timestamp(seg["end"], "vtt")
            text = seg["text"].strip()
            f.write(f"{i}\n{start} --> {end}\n{text}\n\n")
    return output_path


def write_json(result, output_path):
    """Write JSON transcript with segments."""
    import json
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
    return output_path


WRITERS = {
    "txt": (write_txt, ".txt"),
    "srt": (write_srt, ".srt"),
    "vtt": (write_vtt, ".vtt"),
    "json": (write_json, ".json"),
}


def transcribe_file(filepath: str, model, output_dir: str | None, fmt: str) -> list[str]:
    """Transcribe a single file and write output(s). Returns list of output paths."""
    filepath = filepath.strip().strip("'\"")  # handle drag-drop quoting

    if not os.path.isfile(filepath):
        print(f"  ⚠️  File not found: {filepath}")
        return []

    basename = os.path.splitext(os.path.basename(filepath))[0]
    out_dir = output_dir or os.path.dirname(os.path.abspath(filepath))
    os.makedirs(out_dir, exist_ok=True)

    print(f"\n🎙️  Transcribing: {os.path.basename(filepath)}")
    start_time = time.time()

    result = model.transcribe(filepath, verbose=False)

    elapsed = time.time() - start_time
    print(f"   ✅  Done in {elapsed:.1f}s")

    formats = WRITERS.keys() if fmt == "all" else [fmt]
    outputs = []
    for f in formats:
        writer, ext = WRITERS[f]
        out_path = os.path.join(out_dir, basename + ext)
        writer(result, out_path)
        outputs.append(out_path)
        print(f"   📄  Saved: {out_path}")

    return outputs


def interactive_mode(model, output_dir: str | None, fmt: str):
    """Run in interactive mode — accept drag-and-dropped or pasted paths."""
    print("\n╔══════════════════════════════════════════════════╗")
    print("║       whisper-local — Interactive Mode           ║")
    print("╠══════════════════════════════════════════════════╣")
    print("║  Drag/drop audio or video files, or paste paths.║")
    print("║  Type 'q' or 'quit' to exit.                    ║")
    print("╚══════════════════════════════════════════════════╝\n")

    while True:
        try:
            user_input = input("📂  Drop file(s) here: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\nBye! 👋")
            break

        if user_input.lower() in ("q", "quit", "exit"):
            print("Bye! 👋")
            break

        if not user_input:
            continue

        # Handle multiple files pasted on one line (space-separated, possibly quoted)
        paths = _parse_paths(user_input)
        for p in paths:
            if not _is_supported(p):
                print(f"  ⚠️  Skipping unsupported file: {p}")
                continue
            transcribe_file(p, model, output_dir, fmt)


SUPPORTED_EXTENSIONS = {".mp4", ".m4a", ".mp3", ".wav", ".webm", ".ogg", ".flac"}


def _is_supported(filepath: str) -> bool:
    """Check if the file has a supported audio/video extension."""
    return os.path.splitext(filepath.strip().strip("'\""))[1].lower() in SUPPORTED_EXTENSIONS


def _parse_paths(raw: str) -> list[str]:
    """Parse drag-and-dropped paths which may be quoted or space-separated."""
    paths = []
    # Try shell-style splitting (handles quoted paths with spaces)
    import shlex
    try:
        paths = shlex.split(raw)
    except ValueError:
        # Fallback: split on common separators
        paths = [raw]

    # Expand globs
    expanded = []
    for p in paths:
        p = p.strip().strip("'\"")
        g = glob.glob(p)
        if g:
            expanded.extend(g)
        else:
            expanded.append(p)
    return expanded


def main():
    parser = argparse.ArgumentParser(
        description="🎙️  whisper-local — Transcribe audio/video files locally using OpenAI Whisper",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python transcribe.py recording.m4a
  python transcribe.py *.m4a --model large --format srt
  python transcribe.py                          # interactive mode
        """,
    )
    parser.add_argument("files", nargs="*", help="Audio/video file(s) to transcribe")
    parser.add_argument(
        "--model",
        default="medium",
        choices=["tiny", "base", "small", "medium", "large"],
        help="Whisper model size (default: medium). Larger = more accurate but slower.",
    )
    parser.add_argument("--output", "-o", default=None, help="Output directory for transcripts")
    parser.add_argument(
        "--format",
        "-f",
        default="txt",
        choices=["txt", "srt", "vtt", "json", "all"],
        help="Output format (default: txt)",
    )
    args = parser.parse_args()

    # Check deps before loading anything heavy
    check_dependencies()

    import whisper

    print(f"\n⏳  Loading Whisper model '{args.model}'...")
    model = whisper.load_model(args.model)
    print(f"✅  Model loaded!\n")

    if args.files:
        # Batch mode — process files from arguments
        mp4_files = []
        for f in args.files:
            expanded = glob.glob(f)
            mp4_files.extend(expanded if expanded else [f])

        total = len(mp4_files)
        print(f"📁  Processing {total} file(s)...\n")

        all_outputs = []
        for i, fpath in enumerate(mp4_files, 1):
            print(f"[{i}/{total}]", end="")
            if not _is_supported(fpath):
                print(f"  ⚠️  Skipping unsupported file: {fpath}")
                continue
            outputs = transcribe_file(fpath, model, args.output, args.format)
            all_outputs.extend(outputs)

        print(f"\n🎉  All done! Generated {len(all_outputs)} transcript(s).")
    else:
        # Interactive mode
        interactive_mode(model, args.output, args.format)


if __name__ == "__main__":
    main()
