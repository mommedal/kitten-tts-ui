"""Smoke test for the fast ONNX model: languages, voices, and how fast it renders."""
import time

import soundfile as sf

from kittenml import KittenTTS

t0 = time.time()
m = KittenTTS("KittenML/kitten-tts-2-mini")
print(f"loaded in {time.time() - t0:.1f}s | device={m.device} threads={m.threads} "
      f"providers={m.providers} rate={m.sample_rate}", flush=True)
print(f"languages: {m.languages}", flush=True)
print(f"english voices: {[v['name'] for v in m.voices('en')][:12]}", flush=True)

text = "Hello there. This is Kitten T T S running on the CPU."
for run in (1, 2):
    t0 = time.time()
    audio = m.generate(text, language="en")
    elapsed = time.time() - t0
    seconds = len(audio) / m.sample_rate
    print(f"run {run}: {seconds:.2f}s audio in {elapsed:.2f}s "
          f"({seconds / elapsed:.1f}x realtime)", flush=True)
    if run == 1:
        sf.write(r"D:\AI\KittenTTS\out\mini_hello.wav", audio, m.sample_rate)

paragraph = (
    "Voice cloning lets a model borrow the sound of a speaker from a short recording. "
    "The big model does it in about ten times real time on this machine, which is fine "
    "for a finished clip but slow for experimenting. This smaller model skips cloning "
    "entirely and just reads the words, and it does that in a fraction of a second."
)
t0 = time.time()
audio = m.generate(paragraph, language="en")
elapsed = time.time() - t0
seconds = len(audio) / m.sample_rate
print(f"paragraph: {seconds:.2f}s audio in {elapsed:.2f}s ({seconds / elapsed:.1f}x realtime)",
      flush=True)
sf.write(r"D:\AI\KittenTTS\out\mini_para.wav", audio, m.sample_rate)
