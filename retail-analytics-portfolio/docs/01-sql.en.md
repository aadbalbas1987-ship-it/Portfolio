# SQL practice: Three queries to explain

[Español](01-sql.md) · **English**

Open the generated database with DB Browser for SQLite or `sqlite3 output-demo/retail.sqlite`. Try each exercise before using the files under `sql/` as answers.

1. **Sales by country.** Sum `line_total_pence` only when `line_kind = 'sale'`; group by `country`. Divide by 100.0 at the end to show pounds. Explain why counting rows is not an order count.
2. **Monthly cancellations.** Group by the first seven characters of `invoice_date` and separate sales and cancellations with `CASE`. Divide the magnitude of cancellations by gross sales for that month, not by net sales. Use `NULLIF` for a zero denominator.
3. **Repeat customers.** Exclude unidentified customers only here. Use `COUNT(DISTINCT invoice_id)` to find those with at least two invoices classified as sales. It measures repeat purchases in the observed window, not retention.

## Cross-check

Take one country and month and compare a direct-filter calculation with the summary. Document the period, currency, and what was excluded and why. That makes a portfolio stronger than a screenshot alone.

If you don't have the `sqlite3` executable, Python's bundled SQLite can run the first query:

```bash
python - <<'PYTHON'
import sqlite3
from pathlib import Path

with sqlite3.connect("file:output-demo/retail.sqlite?mode=ro", uri=True) as db:
    rows = db.execute(Path("sql/01_kpis.sql").read_text())
    print([column[0] for column in rows.description])
    print(*rows, sep="\n")
PYTHON
```

For the second query, change only the file name to `sql/02_evolution.sql`. For the historical data, switch the database folder to `output-uci`.
