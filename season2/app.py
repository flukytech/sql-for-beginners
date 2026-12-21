# Season 2, lesson 5: the app. Type a question, see the SQL and the answer on one screen.
# Start it with:  python app.py     then open  http://127.0.0.1:5000
import sys
from flask import Flask, request, render_template_string
from shop_ai import ask

app = Flask(__name__)

PAGE = """
<!doctype html>
<title>Pipalnook Tea: ask the shop</title>
<style>
  body  { font-family: sans-serif; max-width: 900px; margin: 40px auto; font-size: 18px; }
  input { width: 75%; font-size: 18px; padding: 8px; }
  pre   { background: #f3f0e8; padding: 12px; white-space: pre-wrap; }
  table { border-collapse: collapse; }
  td, th { border: 1px solid #999; padding: 6px 12px; }
</style>
<h1>Ask the shop</h1>
<form method="post">
  <input name="question" value="{{ question }}" placeholder="Which product sold the most?" autofocus>
  <button>Ask</button>
</form>
{% if sql %}
  <h3>The SQL the AI wrote</h3>
  <pre>{{ sql }}</pre>
  {% if notes|length > 1 %}<h3>What happened</h3><pre>{{ notes|join("\n") }}</pre>{% endif %}
  {% if rows is none %}
    <p><b>No answer.</b></p>
  {% else %}
    <h3>The answer ({{ rows|length }} rows)</h3>
    <table>
      <tr>{% for name in columns %}<th>{{ name }}</th>{% endfor %}</tr>
      {% for row in rows[:100] %}
        <tr>{% for value in row %}<td>{{ value }}</td>{% endfor %}</tr>
      {% endfor %}
    </table>
  {% endif %}
{% endif %}
"""

@app.route("/", methods=["GET", "POST"])
def home():
    question = request.values.get("question", "").strip()      # from the box, or from ?question= in the address
    sql, columns, rows, notes = None, [], None, []
    if question:
        sql, columns, rows = ask(question, show=notes.append)     # every try and error goes into notes
    return render_template_string(PAGE, question=question, sql=sql, columns=columns, rows=rows, notes=notes)

if __name__ == "__main__":
    # Only this computer can open it. On a Mac, AirPlay already uses port 5000: run  python app.py 5001
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    app.run(port=port)
