#!/bin/bash
# whisper-local setup script
# Run this once to install dependencies.

set -e

echo "🔧  Setting up whisper-local..."
echo ""

# Check Python version
python3 --version 2>/dev/null || {
    echo "❌  Python 3 is required. Install it from https://python.org"
    exit 1
}

# Check ffmpeg (required by whisper for audio extraction)
if ! command -v ffmpeg &>/dev/null; then
    echo "⚠️   ffmpeg not found — it's required for audio extraction."
    echo ""
    if [[ "$OSTYPE" == "darwin"* ]]; then
        echo "Install with Homebrew:"
        echo "  brew install ffmpeg"
    elif [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "Install with apt:"
        echo "  sudo apt update && sudo apt install ffmpeg"
    else
        echo "Download from: https://ffmpeg.org/download.html"
    fi
    echo ""
    echo "Install ffmpeg, then re-run this script."
    exit 1
fi

echo "✅  ffmpeg found: $(ffmpeg -version 2>&1 | head -1)"
echo ""

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦  Creating virtual environment..."
    python3 -m venv venv
fi

echo "📦  Activating virtual environment..."
source venv/bin/activate

echo "📦  Installing dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "════════════════════════════════════════════════"
echo "  ✅  Setup complete!"
echo ""
echo "  To use whisper-local:"
echo ""
echo "    source venv/bin/activate"
echo "    python transcribe.py video.mp4"
echo ""
echo "  Or run in interactive (drag & drop) mode:"
echo ""
echo "    source venv/bin/activate"
echo "    python transcribe.py"
echo "════════════════════════════════════════════════"
