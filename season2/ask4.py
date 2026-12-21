# Season 2, lesson 4: two locks, so the AI can never change the shop.
#   Lock 1 (this lesson): we look at the SQL first. Only SELECT or WITH may run.
#   Lock 2 (since lesson 2): the file is opened read-only, so SQLite itself says no.
import sqlite3, sys
import anthropic

question = sys.argv[1]
db = sqlite3.connect("file:shop.db?mode=ro", uri=True)          # lock 2

def describe(db):
    """The tables, plus the real values of every short text column (10 values or fewer)."""
    text = []
    for name, sql in db.execute("SELECT name, sql FROM sqlite_master WHERE type = 'table'"):
        text.append(sql)
        for col in db.execute(f"PRAGMA table_info({name})"):
            if col[2] == "TEXT":
                values = [v[0] for v in db.execute(f"SELECT DISTINCT {col[1]} FROM {name} LIMIT 11")]
                if len(values) <= 10:
                    text.append(f"  -- {name}.{col[1]} values: {values}")
    return "\n".join(text)

def only_reads(sql):
    """Lock 1: the first word (after any -- comment lines) must be SELECT or WITH."""
    lines = [line for line in sql.splitlines() if not line.strip().startswith("--")]
    words = " ".join(lines).split()
    return len(words) > 0 and words[0].upper() in ("SELECT", "WITH")

client = anthropic.Anthropic()
reply = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=2000,
    output_config={"effort": "low"},
    messages=[{"role": "user", "content":
        "Here are the tables of our shop's SQLite database:\n\n" + describe(db) +
        "\n\nWrite one SQLite query that answers the question. Reply with the SQL only, no explanation.\n\nQuestion: " + question}],
)
if reply.stop_reason == "refusal":
    sys.exit("The AI did not answer this question.")
sql = reply.content[-1].text.strip().removeprefix("```sql").removesuffix("```").strip()
print("SQL:", sql)

if not only_reads(sql):
    sys.exit("Lock 1: stopped. This SQL would change the shop, and this program only reads.")

try:
    for row in db.execute(sql):
        print(row)
except sqlite3.OperationalError as error:
    print("Lock 2: SQLite said:", error)
