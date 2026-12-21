# Season 2, lesson 6: when the SQL fails, the AI reads the error and tries again (at most 2 more times).
import sys
from shop_ai import ask

sql, columns, rows = ask(sys.argv[1], retries=2)
if rows is None:
    sys.exit("No answer.")
print(columns)
for row in rows:
    print(row)
