# Season 3: A voice agent that does real shop jobs

In Season 2 the AI wrote one query for one question. Here the AI (Claude, through the Anthropic API) works like a helper at the shop: it looks at the tables, runs as many read-only queries as a job needs, and asks you before it changes anything. In the later lessons you talk to it and it talks back.

The API is paid per use. One job is a few calls; the Usage page of the Anthropic Console shows the tokens and the cost.

## Start

1. Get an API key at console.anthropic.com and save it as a Codespaces secret named `ANTHROPIC_API_KEY` (Season 2 shows how).
2. In the terminal:

   ```
   cd season3
   pip install -r requirements.txt
   sqlite3 shop.db < stock.sql
   python agent.py
   ```

3. For the voice lessons, download the two voice files once. To ask with your own voice, record a short question on your phone or computer, save it as a wav file, and upload it into the `season3` folder (right-click the folder, **Upload...**).

   ```
   python get_models.py
   ```

## Files

| File | What it does |
|---|---|
| `stock.sql` | Adds a `stock` table: units left and the reorder level for each product |
| `agent.py` | The agent. Type a job after `You:`, or give one job: `python agent.py "Which products are running low?"` |
| `voice.py` | `python voice.py --hear question.wav` prints what it heard. `python voice.py question.wav` also sends it to the agent and says the answer into `answer.wav` |
| `day.py` | One day at the shop by voice: five jobs, each checked against the shop, and a score |
| `get_models.py` | Downloads the open Kokoro voice files into `models/` |

## The safety rules in agent.py

- Questions only read the shop. The read tool accepts only `SELECT` or `WITH`.
- Any change is shown to you in plain words first, and runs only if you type `yes`.
- Before a change, a backup of `shop.db` goes into `backups/`, and the change is written to `actions.log`.
- `undo` puts the last backup back.
- The agent never sends a message to anyone. It can only write a draft for you to read.

## Made a mess?

Get a fresh copy of the shop:

```
cp ../season2/shop.db shop.db
sqlite3 shop.db < stock.sql
```

`shop.db` here is a copy of the made-up Pipalnook Tea shop. Its customers and orders are not real.
