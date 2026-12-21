# Season 2, lesson 2: give the AI our tables, so it stops guessing names.
import sqlite3, sys
import anthropic

question = sys.argv[1]
db = sqlite3.connect("file:shop.db?mode=ro", uri=True)          # read-only: this program can never change the shop
tables = "\n".join(row[0] for row in db.execute("SELECT sql FROM sqlite_master WHERE type = 'table'"))

client = anthropic.Anthropic()
reply = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=2000,
    output_config={"effort": "low"},
    messages=[{"role": "user", "content":
        "Here are the tables of our shop's SQLite database:\n\n" + tables +
        "\n\nWrite one SQLite query that answers the question. Reply with the SQL only, no explanation.\n\nQuestion: " + question}],
)
if reply.stop_reason == "refusal":
    sys.exit("The AI did not answer this question.")
sql = reply.content[-1].text.strip().removeprefix("```sql").removesuffix("```").strip()
print("SQL:", sql)
for row in db.execute(sql):
    print(row)
