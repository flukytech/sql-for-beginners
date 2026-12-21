# Season 2, lesson 3: also show the AI how the words are really written, so 'tea' can't miss 'Tea'.
import sqlite3, sys
import anthropic

question = sys.argv[1]
db = sqlite3.connect("file:shop.db?mode=ro", uri=True)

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
for row in db.execute(sql):
    print(row)
