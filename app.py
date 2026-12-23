"""KittenTTS 2 unified web UI, styled like KittenML's official gradio_demo.py.

Pick the model at the top of the page:
  * KittenTTS 2 (1.7B)  - 115 voices, expression tags, voice cloning. Slow on CPU (~0.1x realtime).
  * KittenTTS 2 Mini    - 82M ONNX model, 16 languages, no cloning. Fast (~3x realtime on CPU).

The structure/components come from gradio_demo.py, while the look (theme, CSS, logo,
cat-doodle backdrop) is the dark version in theme.py.
"""
import argparse
import base64
import time

import gradio as gr
import gradio_demo as gd
import numpy as np
import soundfile as sf
from kittenml import KittenTTS
from theme import DARK_CSS, DARK_THEME

FULL_MODEL = "KittenML/kitten-tts-2"
MINI_MODEL = "KittenML/kitten-tts-2-mini"

FULL_LABEL = "KittenTTS 2 · 1.7B  (cloning, slow)"
MINI_LABEL = "KittenTTS 2 Mini · fast  (no cloning)"

LANG_NAMES = {
    "en": "English", "de": "German", "es": "Spanish", "it": "Italian", "pt": "Portuguese",
    "ru": "Russian", "hi": "Hindi", "da": "Danish", "fi": "Finnish", "fr": "French",
    "ja": "Japanese", "ko": "Korean", "nl": "Dutch", "sv": "Swedish", "sw": "Swahili",
    "tr": "Turkish",
}

# The 1.7B's voices.json has no language field; the language is implied by each voice's
# voice_id ("ar_arabic", "156_news_es", "162_waiter_fr", ...; everything else is English).
FULL_LANG_ORDER = [
    "en", "ar", "zh", "nl", "fr", "de", "hi", "id",
    "it", "ja", "ko", "pl", "pt", "ru", "es", "tr",
]
FULL_LANG_NAMES = {
    "en": "English", "ar": "Arabic", "zh": "Chinese", "nl": "Dutch", "fr": "French",
    "de": "German", "hi": "Hindi", "id": "Indonesian", "it": "Italian", "ja": "Japanese",
    "ko": "Korean", "pl": "Polish", "pt": "Portuguese", "ru": "Russian", "es": "Spanish",
    "tr": "Turkish",
}

DEFAULT_TEXT = "Hello there. This is Kitten T T S running on the CPU."

# Both models live in memory once loaded. {"full": (model, load_seconds), "mini": ...}
_MODELS = {}


def get_full():
    if "full" not in _MODELS:
        t0 = time.time()
        _MODELS["full"] = (KittenTTS(FULL_MODEL), time.time() - t0)
    return _MODELS["full"]


def get_mini():
    if "mini" not in _MODELS:
        t0 = time.time()
        _MODELS["mini"] = (KittenTTS(MINI_MODEL), time.time() - t0)
    return _MODELS["mini"]


def to_int16(audio):
    return (np.clip(audio, -1.0, 1.0) * 32767).astype(np.int16)


# ── model switching ───────────────────────────────────────────────────────────
def full_voice_language(voice_id):
    """Language code for a 1.7B voice, read from its voice_id (default English)."""
    vid = str(voice_id or "").lower()
    head = vid.split("_", 1)[0]
    tail = vid.rsplit("_", 1)[-1]
    if head in FULL_LANG_NAMES and head != "en":
        return head
    if tail in FULL_LANG_NAMES and tail != "en":
        return tail
    return "en"


def full_voices_by_lang(m):
    """{language code: [voice names]} for the 1.7B's built-in voices."""
    groups = {code: [] for code in FULL_LANG_ORDER}
    for name in m.available_voices:
        spec = m.voices.get(name) or {}
        code = full_voice_language(spec.get("voice_id", name))
        groups.setdefault(code, []).append(name)
    return groups


def full_default_voice(m, names):
    """The model's default voice if it belongs to this language, else the first voice."""
    default_voice = m.config.get("default_voice", "Bruno")
    return default_voice if default_voice in names else (names[0] if names else None)


def on_model(label):
    try:
        if label == FULL_LABEL:
            m, load_s = get_full()
            groups = full_voices_by_lang(m)
            lang_choices = [(FULL_LANG_NAMES[c], c) for c in FULL_LANG_ORDER if groups.get(c)]
            default_voice = m.config.get("default_voice", "Bruno")
            default_lang = full_voice_language(
                (m.voices.get(default_voice) or {}).get("voice_id", "")
            )
            names = groups.get(default_lang, [])
            value = full_default_voice(m, names)
            preview = voice_preview(value)
            return (
                gr.update(visible=True),
                gr.update(visible=False),
                gr.update(choices=lang_choices, value=default_lang),
                gr.update(choices=names, value=value),
                preview,
                gr.update(),
                gr.update(),
                f"**{FULL_LABEL}** ready (loaded in {load_s:.0f} s). "
                "Pick a language, then a voice — the voice sets what language it "
                "speaks, so type your text in that language. "
                "Expect ~30–50 s per short sentence on this CPU.",
                None,
            )
        m, load_s = get_mini()
        langs = [(LANG_NAMES.get(code, code), code) for code in m.languages]
        en_voices = [v["name"] for v in m.voices("en")]
        return (
            gr.update(visible=False),
            gr.update(visible=True),
            gr.update(),
            gr.update(),
            None,
            gr.update(choices=langs, value="en"),
            gr.update(choices=en_voices, value=en_voices[0]),
            f"**{MINI_LABEL}** ready (loaded in {load_s:.0f} s). "
            "A few seconds per sentence; no voice cloning.",
            None,
        )
    except Exception as error:  # noqa: BLE001 - surface load failures in the UI
        raise gr.Error(f"Could not load {label}: {error}") from error


def on_language(lang):
    m, _ = get_mini()
    names = [v["name"] for v in m.voices(lang)]
    return gr.update(choices=names, value=names[0] if names else None)


def on_full_language(lang):
    m, _ = get_full()
    names = full_voices_by_lang(m).get(lang, [])
    return gr.update(choices=names, value=full_default_voice(m, names))


def voice_preview(voice):
    """The built-in voice's own reference clip, as audio data (as in the official demo)."""
    if "full" not in _MODELS or not voice:
        return None
    m, _ = _MODELS["full"]
    spec = m.voices.get(voice)
    if not spec:
        return None
    try:
        audio, rate = sf.read(spec["reference"], dtype="float32", always_2d=True)
    except Exception:  # noqa: BLE001 - a missing preview must not break generation
        return None
    return (rate, to_int16(audio.mean(axis=1)))


# ── generation ────────────────────────────────────────────────────────────────
def report(audio, rate, elapsed):
    seconds = len(audio) / rate
    speed = seconds / elapsed if elapsed else 0.0
    return f"{seconds:.2f} s of audio in {elapsed:.2f} s  ({speed:.2f}x realtime)"


def gen_full(voice, reference, transcript, text, preset):
    text = str(text or "").strip()
    if not text:
        raise gr.Error("Type some text to speak.")
    m, _ = get_full()
    kwargs = {"preset": preset, "voice": voice}
    if reference:
        kwargs.pop("voice")
        kwargs["reference"] = reference
        kwargs["reference_text"] = (str(transcript or "").strip() or None)
    t0 = time.time()
    try:
        audio = m.generate(text, **kwargs)
    except Exception as error:  # noqa: BLE001
        raise gr.Error(str(error)) from error
    elapsed = time.time() - t0
    return (m.sample_rate, to_int16(audio)), report(audio, m.sample_rate, elapsed)


def gen_mini(language, voice, speed, text):
    text = str(text or "").strip()
    if not text:
        raise gr.Error("Type some text to speak.")
    m, _ = get_mini()
    t0 = time.time()
    try:
        audio = m.generate(text, language=language, voice=voice, speed=float(speed))
    except Exception as error:  # noqa: BLE001
        raise gr.Error(str(error)) from error
    elapsed = time.time() - t0
    return (m.sample_rate, to_int16(audio)), report(audio, m.sample_rate, elapsed)


# ── interface ─────────────────────────────────────────────────────────────────
def build_app(initial_label):
    with gr.Blocks(title="KittenTTS 2 Demo") as demo:
        gr.HTML(
            f'<div id="kitten-header">{gd._LOGO_SVG}<span class="wordmark">KittenML</span></div>'
            f'<div id="kitten-tagline">KittenTTS 2 Demo<span class="sub">One page, two models — '
            'the 1.7B with voice cloning, or Mini for speed.</span></div>',
            padding=False,
        )

        model = gr.Radio([MINI_LABEL, FULL_LABEL], value=initial_label, label="Model")
        status = gr.Markdown("Loading model…")

        with gr.Row():
            # ── left: controls ────────────────────────────────────────────
            with gr.Column(scale=1):
                # 1.7B panel
                with gr.Column(visible=initial_label == FULL_LABEL) as full_col:
                    full_lang = gr.Dropdown(choices=[], value="en", label="Language")
                    full_voice = gr.Dropdown(choices=[], value=None, label="Voice")
                    full_preview = gr.Audio(label="Reference clip (this voice)", type="numpy",
                                            interactive=False)
                    with gr.Accordion("Expression tags (early beta)", open=False):
                        gr.Markdown(gd.tags_help())
                    full_text = gr.Textbox(label="Text to speak", lines=3, value=DEFAULT_TEXT)
                    full_tags = gr.HighlightedText(
                        visible=False, show_legend=False, label="Detected controls",
                        color_map=gd.TAG_COLORS, combine_adjacent=False,
                    )
                    full_preset = gr.Radio(["stable", "expressive"], value="expressive",
                                           label="Preset", info="Expressive is livelier.")
                    with gr.Accordion("Voice cloning — upload or record a reference", open=False):
                        gr.Markdown(
                            "Give the model 5–30 seconds of a single speaker. Leaving the "
                            "transcript empty makes **Whisper** fill it in — that downloads "
                            "~1.5 GB and is slow on CPU, so pasting the transcript yourself is "
                            "much faster. Only clone voices you have permission to use."
                        )
                        full_ref = gr.Audio(label="Reference clip", type="filepath",
                                            sources=["upload", "microphone"])
                        full_transcript = gr.Textbox(
                            label="Reference transcript (optional)", lines=2,
                            placeholder="What is said in the clip. Empty = transcribe with Whisper.",
                        )
                    full_go = gr.Button("Generate", variant="primary")

                # Mini panel
                with gr.Column(visible=initial_label == MINI_LABEL) as mini_col:
                    mini_lang = gr.Dropdown(choices=[], value="en", label="Language")
                    mini_voice = gr.Dropdown(choices=[], value=None, label="Voice")
                    mini_speed = gr.Slider(0.5, 2.0, value=1.0, step=0.05, label="Speed")
                    mini_text = gr.Textbox(
                        label="Text to speak", lines=3, value=DEFAULT_TEXT,
                        info="No cloning and no expression tags on this model.",
                    )
                    mini_go = gr.Button("Generate", variant="primary")

            # ── right: output ─────────────────────────────────────────────
            with gr.Column(scale=1):
                out_audio = gr.Audio(label="Generated speech", type="numpy", interactive=False)
                out_status = gr.Markdown(elem_id="kitten-status")

        gr.HTML(
            '<div id="kitten-footer">KittenML — open-source tiny frontier models for edge '
            'devices &nbsp;·&nbsp; <a href="https://kittenml.com/" target="_blank" '
            'rel="noopener">kittenml.com</a> &nbsp;·&nbsp; <a href="https://github.com/'
            'KittenML/KittenTTS" target="_blank" rel="noopener">GitHub</a></div>',
            padding=False,
        )

        switch_outputs = [full_col, mini_col, full_lang, full_voice, full_preview, mini_lang,
                          mini_voice, status, out_audio]
        model.change(on_model, model, switch_outputs)
        # Load whichever model is pre-selected as soon as the page opens.
        demo.load(on_model, model, switch_outputs)
        full_lang.change(on_full_language, full_lang, full_voice)
        full_voice.change(voice_preview, full_voice, full_preview)
        full_text.change(gd.tag_preview, full_text, full_tags)
        mini_lang.change(on_language, mini_lang, mini_voice)
        full_go.click(gen_full, [full_voice, full_ref, full_transcript, full_text, full_preset],
                      [out_audio, out_status])
        mini_go.click(gen_mini, [mini_lang, mini_voice, mini_speed, mini_text],
                      [out_audio, out_status])

    # One generation at a time: both models share the CPU.
    return demo.queue(default_concurrency_limit=1)


def main():
    parser = argparse.ArgumentParser(description="KittenTTS 2 unified UI")
    parser.add_argument("--model", choices=["full", "mini"], default="mini",
                        help="which model to load first (default: mini; the other loads only "
                             "when selected in the UI)")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=7860)
    args = parser.parse_args()

    initial = FULL_LABEL if args.model == "full" else MINI_LABEL
    pattern = "data:image/svg+xml;base64," + base64.b64encode(gd._CAT_PATTERN_SVG.encode()).decode()
    print(f"Starting KittenTTS UI on http://{args.host}:{args.port} (first model: {args.model})",
          flush=True)
    build_app(initial).launch(
        server_name=args.host, server_port=args.port, show_error=True,
        theme=DARK_THEME, css=DARK_CSS.replace("PATTERN_URI", pattern), js=gd.JS,
    )


if __name__ == "__main__":
    main()
