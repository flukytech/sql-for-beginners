# Season 2: Text to SQL with AI

The AI (Claude, through the Anthropic API) writes the SQL, and you check it with what you learned in Season 1.

The API is paid per use. Each question is one call, or a few if the AI retries; the Usage page of the Anthropic Console shows the tokens and the cost.

## Start

1. Get an API key at console.anthropic.com.
2. Save it as a Codespaces secret, so it never sits in a file: on GitHub, **Settings**, **Codespaces**, **New secret**. Name: `ANTHROPIC_API_KEY`. Choose this repository. Then start a new codespace (or restart yours).
3. In the terminal:

   ```
   cd season2
   pip install -r requirements.txt
   python ask1.py "How many orders did the shop get?"
   ```

## Files, one per lesson

| File | Lesson |
|---|---|
| `ask1.py` | 1. Ask in English; the AI guesses the tables |
| `ask2.py` | 2. Give the AI the tables; read-only file |
| `ask3.py` | 3. Also give the real values, so `'tea'` can't miss `'Tea'` |
| `ask4.py` | 4. Two locks: only SELECT or WITH, and a read-only file |
| `app.py` + `shop_ai.py` | 5. The app: question, SQL and answer on one page (`python app.py`) |
| `ask6.py` | 6. When the SQL fails, the AI reads the error and tries again |
| `eval.py` + `questions.json` | 7. 20 questions with known answers, scored |

`shop.db` here is a copy of the shop. These programs only read it.
