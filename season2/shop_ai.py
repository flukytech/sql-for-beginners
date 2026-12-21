# Season 2, lessons 5-7: everything we built so far, in one file the app can use.
#   describe()   lesson 3: the tables and the real values of short text columns
#   only_reads() lesson 4: lock 1, only SELECT or WITH may run
#   ask()        lesson 6: if the SQL fails, the AI reads the error and tries again
import sqlite3
import anthropic

client = anthropic.Anthropic()          # reads your key from ANTHROPIC_API_KEY

def open_shop():
    return sqlite3.connect("file:shop.db?mode=ro", uri=True)    # lock 2: read-only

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

def first_word(sql):
    """The first word of the SQL, skipping any -- comment lines."""
    lines = [line for line in sql.splitlines() if not line.strip().startswith("--")]
    words = " ".join(lines).split()
    return words[0].upper() if words else ""

def only_reads(sql):
    """Lock 1: the first word must be SELECT or WITH."""
    return first_word(sql) in ("SELECT", "WITH")

def ask(question, retries=2, show=print):
    """Ask the AI for SQL and run it. On an error, send the error back (at most `retries` times).
    Gives back (sql, column names, rows); rows is None if every try failed."""
    db = open_shop()
    messages = [{"role": "user", "content":
        "Here are the tables of our shop's SQLite database:\n\n" + describe(db) +
        "\n\nWrite one SQLite query that answers the question. Reply with the SQL only, no explanation.\n\nQuestion: " + question}]

    for attempt in range(1, retries + 2):
        reply = client.messages.create(model="claude-opus-5-5", max_tokens=2000,
                                       output_config={"effort": "low"}, messages=messages)
        if reply.stop_reason == "refusal":
            return "(the AI did not answer)", [], None
        sql = reply.content[-1].text.strip().removeprefix("```sql").removesuffix("```").strip()
        show(f"Try {attempt} SQL: {sql}")

        if first_word(sql) in ("INSERT", "UPDATE", "DELETE", "DROP", "ALTER", "CREATE", "REPLACE"):
            show("Lock 1: stopped. This program only reads the shop.")
            return sql, [], None              # never retry a change: a person must decide
        try:
            if not only_reads(sql):           # lock 1: words instead of SQL never reach the shop
                raise sqlite3.Error(f"the reply is not a SELECT query, it starts with '{first_word(sql)}'")
            cursor = db.execute(sql)
            rows = cursor.fetchall()
            return sql, [c[0] for c in cursor.description], rows
        except sqlite3.Error as error:
            show(f"Try {attempt} error: {error}")
            if "readonly" in str(error):
                return sql, [], None          # lock 2 said no to a change: never retry that either
            # Lesson 6: give the AI its own SQL and the error, and ask again.
            messages.append({"role": "assistant", "content": reply.content})   # its whole reply, unchanged
            messages.append({"role": "user", "content":
                f"SQLite gave this error: {error}\nWrite the corrected SQLite query. Reply with the SQL only."})
    return sql, [], None
