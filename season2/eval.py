# Season 2, lesson 7: 20 questions with known answers. How many does our app get right?
import json, sqlite3
from shop_ai import ask, open_shop

def values(row):
    """A row as a list of values; numbers rounded to 1 decimal, so 56.25 and 56.3 can match."""
    return [round(float(v), 1) if isinstance(v, (int, float)) else v for v in row]

def same_answer(want, got):
    """Fair check: the same number of rows, and every row we want has its values inside one row we got.
    The AI may add extra columns (like a count next to a name); that is not a mistake."""
    if got is None or len(want) != len(got):
        return False
    left = [values(row) for row in got]
    for row in want:
        match = next((g for g in left if all(v in g for v in values(row))), None)
        if match is None:
            return False
        left.remove(match)
    return True

db = open_shop()
questions = json.load(open("questions.json"))
score, misses = 0, []
for number, (question, right_sql) in enumerate(questions, start=1):
    want = db.execute(right_sql).fetchall()
    notes = []                                   # every try and error, kept quiet
    sql, columns, got = ask(question, show=notes.append)
    tries = sum(note.startswith("Try") and "SQL:" in note for note in notes)
    if same_answer(want, got):
        score += 1
        print(f"OK   {number:2}. {question}  ({tries} {'try' if tries == 1 else 'tries'})")
    else:
        print(f"MISS {number:2}. {question}")
        misses.append((number, question, sql, want, got))

print(f"\nScore: {score} out of {len(questions)}")
for number, question, sql, want, got in misses:
    print(f"\n{number}. {question}\n   SQL:  {sql}\n   want: {want[:5]}\n   got:  {None if got is None else got[:5]}")
