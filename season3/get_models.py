# Season 3, lesson 3: download the two open voice files for Kokoro (text to speech) into models/.
# Whisper (speech to text) downloads its own model into models/ the first time voice.py hears something.
import os, urllib.request

BASE = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
os.makedirs("models", exist_ok=True)
for name in ("kokoro-v1.0.int8.onnx", "voices-v1.0.bin"):
    path = os.path.join("models", name)
    if not os.path.exists(path):
        print("downloading", name, "...")
        urllib.request.urlretrieve(BASE + name, path)
    print(name, round(os.path.getsize(path) / 1e6), "MB")
