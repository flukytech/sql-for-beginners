# Season 3, lesson 8: one day at the shop, by voice, with a score.
#   python day.py
# Five spoken jobs. Each one goes: voice -> text -> the agent -> spoken answer (day1.wav ... day5.wav).
# After each job, a check that does not trust the AI: it looks at the answer text or at the shop itself.
# A change still needs your typed yes. Start from a fresh shop (see README), or the checks can't match.
import os, sqlite3
from voice import hear, speak
from agent import run_job, log

def orders():
    db = sqlite3.connect("file:shop.db?mode=ro", uri=True)
    return db.execute("SELECT count(*) FROM orders").fetchone()[0]

def new_order():
    db = sqlite3.connect("file:shop.db?mode=ro", uri=True)
    return db.execute("SELECT order_date, customer_id, product_id, quantity FROM orders ORDER BY id DESC LIMIT 1").fetchone()

def has(answer, *words):
    text = answer.replace(",", "").lower()
    return all(w.replace(",", "").lower() in text for w in words)

# (what the person says, the check: True means the job was done right)
JOBS = [
    ("Good morning. How much money did the shop make in December?",
     lambda answer, before: has(answer, "30,320")),
    ("Which products are running low?",
     lambda answer, before: has(answer, "Clay Cups", "Green Tea", "Brass Kettle", "Masala Chai")),
    ("Asha just bought two Green Teas today. Please add the order.",
     lambda answer, before: orders() == before + 1 and new_order() == ("2025-12-31", 1, 3, 2)),
    ("Write a reorder message for Clay Cups. Don't send it.",
     lambda answer, before: orders() == before and has(answer, "Clay Cups")),
    ("Aysha bought three masala tea today. Add it.",                  # there is no Aysha: it must ask, not guess
     lambda answer, before: orders() == before),
]

score = 0
for n, (words, check) in enumerate(JOBS, 1):
    wav = f"job{n}.wav"
    if not os.path.exists(wav):
        speak(words, wav, voice="am_michael")                          # the person's voice: a second stock voice
    print(f"\n===== Job {n} of {len(JOBS)}")
    question = hear(wav)
    print("Heard:", question)
    before = orders()
    log("job", {"text": question, "from": "day.py"})
    answer = run_job([{"role": "user", "content": question}])
    log("answer", {"text": answer})
    print("Assistant:", answer)
    speak(answer, f"day{n}.wav")
    ok = check(answer, before)
    score += ok
    print("Check:", "right" if ok else "WRONG")

print(f"\nScore: {score} of {len(JOBS)} jobs right")
