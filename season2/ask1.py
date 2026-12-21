# Season 2, lesson 1: ask the shop a question in English. The AI writes the SQL, we run it.
import sqlite3, sys
import anthropic

question = sys.argv[1]
client = anthropic.Anthropic()          # reads your key from ANTHROPIC_API_KEY

reply = client.messages.create(
    model="claude-opus-5-5",
    max_tokens=2000,
    output_config={"effort": "low"},
    messages=[{"role": "user", "content":
        "Write one SQLite query for this question about our shop's database. "
        "Reply with the SQL only, no explanation.\n\nQuestion: " + question}],
)
sql = reply.content[-1].text.strip().removeprefix("```sql").removesuffix("```").strip()
print("SQL:", sql)

db = sqlite3.connect("shop.db")
for row in db.execute(sql):
    print(row)
