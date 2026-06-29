# whisper-local

A small CLI for local audio and video transcription with
[OpenAI Whisper](https://github.com/openai/whisper). It runs on your machine:
no API keys, no cloud transcription, and no uploads.

## Supported Inputs

`whisper-local` accepts common audio and video formats:

- `.mp4`
- `.m4a`
- `.mp3`
- `.wav`
- `.webm`
- `.ogg`
- `.flac`

## Quick Start

```bash
cd whisper-local

# 1. Run setup once.
chmod +x setup.sh
./setup.sh

# 2. Activate the environment.
source venv/bin/activate

# 3. Transcribe a file.
python transcribe.py recording.m4a
```

## Usage

### Pass files directly

```bash
python transcribe.py recording.m4a
python transcribe.py video1.mp4 audio1.mp3
python transcribe.py *.m4a
```

### Interactive Mode

```bash
python transcribe.py
```

Then drag files into the terminal, paste paths, or type `q` to quit.

### Options

| Flag | Description | Default |
| --- | --- | --- |
| `--model` | Whisper model: `tiny`, `base`, `small`, `medium`, `large` | `medium` |
| `--output` / `-o` | Output directory for transcripts | Same folder as input |
| `--format` / `-f` | Output format: `txt`, `srt`, `vtt`, `json`, `all` | `txt` |

### Examples

```bash
# Use a more accurate model.
python transcribe.py lecture.m4a --model large

# Output SRT subtitles.
python transcribe.py interview.mp4 --format srt

# Save all formats to a specific folder.
python transcribe.py *.m4a --format all --output ./transcripts
```

## Model Sizes

| Model | Size | Speed | Accuracy |
| --- | --- | --- | --- |
| `tiny` | ~39 MB | Fastest | Basic |
| `base` | ~74 MB | Fast | Good |
| `small` | ~244 MB | Moderate | Better |
| `medium` | ~769 MB | Slow | Great |
| `large` | ~1550 MB | Slowest | Best |

## Requirements

- Python 3.9+
- `ffmpeg`
- Disk space for the selected Whisper model

On macOS, install `ffmpeg` with Homebrew:

```bash
brew install ffmpeg
```

## Notes

- The first run downloads the selected Whisper model into the local Whisper
  cache.
- Large models and long recordings can be slow on CPU.
- Generated transcripts are written next to the input file unless `--output` is
  provided.
