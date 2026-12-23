# KittenTTS 2 Web UI

A dark-themed [Gradio](https://www.gradio.app/) web interface for **KittenTTS 2**, built on the
layout of KittenML's official demo and restyled with a dark theme, custom CSS and a cat-doodle
backdrop. One page lets you switch between the full **KittenTTS 2 (1.7B)** model and the fast
**KittenTTS 2 Mini (82M ONNX)** model.

![KittenTTS 2 Web UI](docs/screenshot.png)

## Features

- **Two models, one UI** — pick the model at the top of the page; the 1.7B model is only loaded
  the first time you select it.
- **KittenTTS 2 (1.7B)**
  - 115 built-in voices across 17 languages, grouped by language
  - Voice cloning from an uploaded or recorded reference clip (5–30 s, single speaker)
  - Optional reference transcript; leave it empty to auto-transcribe with Whisper (~1.5 GB download)
  - Expression tags helper and live tag highlighting
  - `stable` and `expressive` generation presets
  - Built-in reference-clip preview for every voice
    
- **KittenTTS 2 Mini (82M ONNX)**
  - 16 languages with per-language voice pickers
  - Adjustable speed slider
  - A few seconds per sentence on CPU
    
- **Windows launchers** — `KittenTTS.bat` starts the server minimised, waits for it to answer and
  opens `http://127.0.0.1:7860` in your browser.

- **Self-contained runtime** — the Python environment and model cache live inside the project
  folder; nothing is installed system-wide.

## Requirements

- Windows 10/11 (the launchers are PowerShell/`.bat`; see [Notes](#notes))
- Python **3.12** (tested with 3.12.16)
- Internet access on first run (models are downloaded from Hugging Face into `./cache`)
- A few GB of free disk space for the model cache (no GPU required)

## Quick start

```powershell
git clone https://github.com/mommedal/kitten-tts-ui.git
cd kitten-tts-ui
.\setup.ps1     # creates .venv and installs requirements.txt
.\start.ps1     # opens the UI on http://127.0.0.1:7860
```

`setup.ps1` uses `py -3.12` when available and falls back to `python`. Prefer doing it by hand?

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
.\start.ps1
```

Then open <http://127.0.0.1:7860>.

Or simply double-click **`KittenTTS.bat`** (or **`KittenTTS (Mini first).bat`**), which starts the
server with the same `.venv` and opens the page for you.

The first launch of each model downloads its weights. Downloads are cached in `./cache` and reused
on later runs.

## Usage

```
.\start.ps1              # start with the fast Mini model (default)
.\start.ps1 -Model full  # start with the 1.7B model selected instead
.\start.ps1 -Port 7861   # use another port
```

| Model | Size | Speed on CPU | Voice cloning | Expression tags |
| --- | --- | --- | --- | --- |
| KittenTTS 2 Mini | 82M (ONNX) | Fast — a few seconds per sentence | No | No |
| KittenTTS 2 (1.7B) | 1.7B | Slow — roughly 0.1× realtime | Yes | Yes |

Either way, the model radio button in the UI lets you switch at any time.

## Project structure

```
kitten-tts-ui/
├── app.py                    # unified Gradio UI: model switcher, voices, generation
├── theme.py                  # dark theme and custom CSS
├── gradio_demo.py            # KittenML's official demo, used for shared UI pieces
├── mini_test.py              # small script to try the Mini model from the command line
├── setup.ps1                 # creates .venv and installs requirements.txt
├── start.ps1                 # PowerShell launcher (sets HF_HOME / TORCH_HOME, runs app.py)
├── KittenTTS.bat             # double-click launcher: starts server + opens browser
├── KittenTTS (Mini first).bat# same, with Mini pre-selected
├── requirements.txt          # pinned Python dependencies
├── docs/
│   └── screenshot.png        # UI screenshot used in this README
├── LICENSE
└── .gitignore                # excludes .venv, cache, out, python, ref
```

Not tracked in git: `.venv/` (Python environment), `cache/` (model weights), `out/` (generated
audio), `python/` (local tooling) and `ref/`.

## Notes

- **Windows only for now.** The launchers (`setup.ps1`, `start.ps1`, the `.bat` files) are written
  for PowerShell on Windows. The Gradio app itself (`app.py`) is plain Python, so it may run on
  Linux/macOS with a manual virtual environment, but that path is untested.
- Generation runs one request at a time on the CPU; expect ~30–50 s per short sentence on the
  1.7B model.
- Only clone voices you have permission to use.
- The download and transcription steps may take a while on slow connections.

## Credits

- [KittenML / KittenTTS](https://github.com/KittenML/KittenTTS) — the models and the official
  demo this UI is based on ([kittenml.com](https://kittenml.com/)). `gradio_demo.py` is from that
  demo and remains the work of the KittenML authors.
- [Gradio](https://www.gradio.app/) — the web UI framework.

## License

[MIT](LICENSE) for this project's code. Upstream components keep their own licenses.
