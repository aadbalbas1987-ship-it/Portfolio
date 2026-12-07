# Retail Analytics | From data to dashboard

[Español](README.md) · **English**

A portfolio project by **Andrés Díaz** using historical public data to analyze sales and cancellations for a UK online retailer. The aim is to show where each figure comes from and what to do when the numbers do not reconcile.

**Business question:** Which months and countries account for the most net sales, and where are cancellations most significant?

```text
UCI Online Retail (XLSX) → Python validation and classification → SQLite analysis
                                                  └──────────→ CSV → Power BI
```

## Get started

From the project folder, on Bazzite or another system with Python 3.11+:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python -m src.pipeline data/sample_synthetic.csv --out-dir output-demo
```

Start with the quality report in `output-demo/`. The sample is **synthetic**, for practicing and validating the rules before using real data. Pick a new output directory for each run so you don't overwrite the previous result. On Windows, activate with `.venv\Scripts\Activate.ps1`.

Next, try the public data. Run the download command or get the file from its [official UCI page](https://archive.ics.uci.edu/dataset/352/online+retail) manually.

```bash
python -m src.download_uci "data/raw/Online Retail.xlsx"
python -m src.pipeline "data/raw/Online Retail.xlsx" --out-dir output-uci
```

## Guides

| Guide | What you'll be able to explain |
|---|---|
| [SQL practice](docs/01-sql.en.md) | Group with `GROUP BY`, use explicit denominators, and analyze cancellations. |
| [Power BI](docs/02-power-bi.en.md) | Build a date dimension, GBP measures, and a dashboard that reconciles to SQLite. |
| [n8n automation](docs/03-n8n.en.md) | Receive a synthetic CSV over IMAP, check its schema, and plan batch validation. |
| [Run evidence](docs/04-evidencia.en.md) | Reproduce and compare verified totals. |
| [Sources and references](docs/fuentes.en.md) | Data, definitions, and reference projects. |

## Read the figures correctly

The pipeline computes a SHA-256 fingerprint and processes the same temporary copy of the input. That copy is not published or committed to Git.

The grain is **one invoice line**, not an invoice. Keep cancellation quantities and amounts signed. Here, **commercial net sales = classified sales + signed classified cancellations**; adjustments and zero-charge records are separate. This is not accounting profit or cash flow. Costs are absent, so no margin is reported. Exact repeat rows are flagged for review rather than assumed incorrect.

The source ends on December 9, 2011. **Do not compare that partial December directly with a full month.** A row without a customer ID can still count toward sales but not toward an identified-customer KPI.

## Discuss it in an interview

Show a monthly query, explain why cancellations are signed, and trace one dashboard number to the source. Instead of saying “I know n8n,” show how you'd detect an incomplete file and why you would keep the last valid output.
