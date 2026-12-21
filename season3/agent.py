# Season 3: a shop assistant that does whole jobs in several steps (an agent).
#   python agent.py "Why were sales low in June?"      one job
#   python agent.py                                    talk to it; type "undo" to undo the last change
# It works on shop.db in THIS folder, a copy of the shop. Safety that is always on:
#   reading is read-only; a change is shown in plain words and runs only after you type yes;
#   a backup is taken before every change; every action is written to actions.log.
import datetime, json, os, shutil, sqlite3, sys
import anthropic

SHOP = "shop.db"
client = anthropic.Anthropic()          # reads your key from ANTHROPIC_API_KEY

# ---------- the tools: plain Python functions ----------

def log(action, details):
    """Write one line per action to actions.log, so we can always see what happened."""
    with open("actions.log", "a") as f:
        f.write(json.dumps({"time": datetime.datetime.now().isoformat(timespec="seconds"),
                            "action": action, **details}) + "\n")

def list_tables():
    """The tables, plus the real values of every short text column (from Season 2, lesson 3)."""
    db = sqlite3.connect(f"file:{SHOP}?mode=ro", uri=True)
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
    lines = [line for line in sql.splitlines() if not line.strip().startswith("--")]
    words = " ".join(lines).split()
    return words[0].upper() if words else ""

def run_select(sql):
    """Lock 1: only SELECT or WITH. Lock 2: the file is opened read-only."""
    print(f"   SQL: {sql}")                                        # the SQL is always on screen
    if first_word(sql) not in ("SELECT", "WITH"):
        return "Refused: run_select only runs SELECT or WITH. Use propose_change for changes."
    db = sqlite3.connect(f"file:{SHOP}?mode=ro", uri=True)
    cursor = db.execute(sql)
    rows = cursor.fetchmany(51)
    columns = [c[0] for c in cursor.description]
    text = "\n".join([str(columns)] + [str(r) for r in rows[:50]])
    return text + ("\n(only the first 50 rows shown)" if len(rows) > 50 else "")

def propose_change(sql, plain_words):
    """A change runs only after a person types yes. A backup is taken first, so it can be undone."""
    print(f"\n   The assistant wants to change the shop:\n   >> {plain_words}\n   SQL: {sql}")
    if first_word(sql) not in ("INSERT", "UPDATE", "DELETE"):
        return "Refused: only INSERT, UPDATE or DELETE can be proposed."
    answer = input("   Type yes to do it, anything else to cancel: ").strip().lower()
    if answer != "yes":
        log("change_cancelled", {"sql": sql, "plain_words": plain_words})
        return "The person said no. Nothing was changed."
    os.makedirs("backups", exist_ok=True)
    backup = f"backups/shop_{datetime.datetime.now():%Y%m%d_%H%M%S_%f}.db"
    shutil.copy(SHOP, backup)                                       # backup first
    db = sqlite3.connect(SHOP)
    db.execute("PRAGMA foreign_keys = ON")                          # a sale to customer 99 is refused
    with db:                                                        # one transaction: all or nothing
        changed = db.execute(sql).rowcount
    log("change_done", {"sql": sql, "plain_words": plain_words, "rows": changed, "backup": backup})
    return f"Done. {changed} row(s) changed. Backup: {backup}"

def undo():
    """Only a person can undo: put back the newest backup."""
    backups = sorted(os.listdir("backups")) if os.path.isdir("backups") else []
    if not backups:
        return "Nothing to undo."
    newest = "backups/" + backups[-1]
    shutil.copy(newest, SHOP)
    os.remove(newest)
    log("undo", {"restored": newest})
    return f"Undone: the shop is back to {newest}."

# ---------- what the AI is told about the tools ----------

TOOLS = [
    {"name": "list_tables", "description": "Show the shop's tables, their columns, and the real values of short text columns.",
     "input_schema": {"type": "object", "properties": {}, "required": [], "additionalProperties": False}},
    {"name": "run_select", "description": "Run one read-only SQLite query (SELECT or WITH) and get the rows back.",
     "input_schema": {"type": "object", "properties": {"sql": {"type": "string"}},
                      "required": ["sql"], "additionalProperties": False}},
    {"name": "propose_change", "description": "Propose one INSERT, UPDATE or DELETE. The person sees plain_words and the SQL "
     "and must type yes before it runs. plain_words must repeat every name and number in the change. "
     "A backup is taken before it runs, so the person can undo it by typing undo.",
     "input_schema": {"type": "object", "properties": {"sql": {"type": "string"}, "plain_words": {"type": "string"}},
                      "required": ["sql", "plain_words"], "additionalProperties": False}},
]
TOOLS = [{**tool, "strict": True} for tool in TOOLS]
FUNCTIONS = {"list_tables": list_tables, "run_select": run_select, "propose_change": propose_change}

SYSTEM = """You are the assistant of Pipalnook Tea, a small tea shop. You work on the shop's SQLite database with your tools.
- Look at the tables before your first query.
- The data ends on 2025-12-31. Treat 2025-12-31 as today for words like today, this week or this month.
- Never change anything with run_select. Changes go through propose_change, one change per call.
- The person may have spoken, so names can be misheard: if a name or product does not match the database exactly, ask instead of guessing.
- Before writing to the shop, check the stock where it matters, and say if something is running low.
- Never send messages to anyone. You may write a draft for the person to send.
- Your final answer is read aloud: 2 to 4 short sentences, plain words, numbers in rupees as "Rs", no tables, no markdown."""

# ---------- the loop: the heart of an agent ----------

def run_job(messages, max_steps=12):
    """Call the AI; while it asks for tools, run them and send the results back."""
    for step in range(max_steps):
        reply = client.messages.create(model="claude-opus-5-5", max_tokens=16000, system=SYSTEM,
                                       output_config={"effort": "medium"}, tools=TOOLS, messages=messages)
        messages.append({"role": "assistant", "content": reply.content})      # its whole reply, unchanged
        if reply.stop_reason == "refusal":
            return "The assistant would not do this job."
        if reply.stop_reason != "tool_use":
            return "".join(block.text for block in reply.content if block.type == "text")

        results = []
        for block in reply.content:
            if block.type == "tool_use":
                print(f" step {step + 1}: {block.name}")
                log("tool", {"tool": block.name, "input": block.input})
                try:
                    output = FUNCTIONS[block.name](**block.input)
                    results.append({"type": "tool_result", "tool_use_id": block.id, "content": output})
                except Exception as error:                                       # the AI reads its mistake
                    results.append({"type": "tool_result", "tool_use_id": block.id,
                                    "content": f"Error: {error}", "is_error": True})
        messages.append({"role": "user", "content": results})                    # all results in one message
    return "I stopped: the job took too many steps."

if __name__ == "__main__":
    messages = []                                     # the whole conversation, so it remembers
    one_job = sys.argv[1] if len(sys.argv) > 1 else None
    while True:
        job = one_job or input("\nYou: ").strip()
        if job in ("", "quit", "exit"):
            break
        if job == "undo":
            print(undo())
            continue
        log("job", {"text": job})
        messages.append({"role": "user", "content": job})
        answer = run_job(messages)
        log("answer", {"text": answer})
        print("\nAssistant:", answer)
        if one_job:
            break
