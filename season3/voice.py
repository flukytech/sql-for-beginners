# Season 3, lessons 3-4: talk to the shop assistant, and hear the answer.
#   python voice.py --hear question.wav        only the ear: print what Whisper heard
#   python voice.py question.wav               your voice -> text -> the agent -> answer.wav
#   python voice.py --say "Some words" out.wav  make a wav with the stock voice (to test without a microphone)
# Both models are open and run on this computer's CPU: Whisper (speech to text), Kokoro (text to speech).
# The voices are Kokoro's own stock voices, not a copy of any real person.
import re, sqlite3, sys, time
import soundfile

def shop_words():
    """Names the ear should expect: our products and customers. This helps Whisper spell them right."""
    db = sqlite3.connect("file:shop.db?mode=ro", uri=True)
    names = [r[0] for r in db.execute("SELECT name FROM products UNION ALL SELECT name FROM customers")]
    return "Pipalnook Tea. " + ", ".join(names) + "."

def hear(wav):
    """Speech to text with Whisper (small English model, int8 on the CPU)."""
    from faster_whisper import WhisperModel
    model = WhisperModel("base.en", device="cpu", compute_type="int8", download_root="models")
    parts, info = model.transcribe(wav, language="en", initial_prompt=shop_words())
    return " ".join(part.text.strip() for part in parts)

def for_the_ear(text):
    """Write money the way people say it: 'Rs 7,920' becomes '7,920 rupees'."""
    return re.sub(r"Rs\.?\s?([\d,]+)", r"\1 rupees", text)

def speak(text, wav, voice="hf_alpha"):
    """Text to speech with Kokoro (open model, Apache 2.0 licence).
    hf_alpha is a stock Indian voice; it says Asha and Masala Chai better than the American af_heart."""
    from kokoro_onnx import Kokoro
    kokoro = Kokoro("models/kokoro-v1.0.int8.onnx", "models/voices-v1.0.bin")
    samples, rate = kokoro.create(for_the_ear(text), voice=voice, speed=1.0, lang="en-us")
    soundfile.write(wav, samples, rate)

if __name__ == "__main__":
    if sys.argv[1] == "--say":
        speak(sys.argv[2], sys.argv[3], voice="am_michael")      # a second stock voice for the person
        sys.exit()
    if sys.argv[1] == "--hear":
        start = time.time()
        question = hear(sys.argv[2])
        print(f"Heard ({time.time() - start:.1f} s): {question}")
        sys.exit()

    from agent import run_job, log
    start = time.time()
    question = hear(sys.argv[1])
    print(f"Heard ({time.time() - start:.1f} s): {question}")

    start = time.time()
    log("job", {"text": question, "from": "voice"})
    answer = run_job([{"role": "user", "content": question}])
    log("answer", {"text": answer})
    print(f"\nAssistant ({time.time() - start:.1f} s): {answer}")

    start = time.time()
    speak(answer, "answer.wav")
    print(f"Spoken to answer.wav ({time.time() - start:.1f} s)")
