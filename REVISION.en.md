# First release review

[Español](REVISION.md) · **English**

This release was prepared for sharing without disclosing sensitive data. The projects were checked locally with public or fictional data, not against an ERP, live email, or a production service.

| Project | Issue or risk reviewed | Fix and verification |
| --- | --- | --- |
| 01 · Sales | Replacing an input could separate its fingerprint from the data processed. | Compute the fingerprint and process the same temporary batch copy. A test replaces the source and verifies traceability. The public run retained amounts across 541,909 rows. |
| 02 · Procurement | Alternate date formats could break comparisons; findings were hard-coded to one sample. | Enforce canonical dates, validate columns and IDs, and derive findings from the query. Tested incomplete rows, dates, and category changes. |
| 03 · Collections | A new receivables portfolio could be counted in totals but go missing from the chart. | Derive the chart from the observed portfolios, validate the cut-off, and reconcile amounts. Tested new portfolios, partial balances, and invalid amounts. |
| 04 · Inventory | Inconsistent reservations or fractional quantities could skew coverage. | Reject reservations above stock and incompatible units; verified the coverage threshold and zero-stock case. |
| 05 · Quality | A missing date could be masked by an unexpected one, and a different cut-off could change the SLA. | Verify the complete schedule, fixed time, event order, and treatment of retries and duplicates. |
| 06 · Presentation | The demonstration could be mistaken for company metrics or a production integration. | Keep professional experience, fictional example, and prototype separate. No workplace records are published. |

## Verify the release

Run `python verificar.py` to run 28 local tests, check links, and validate chart structure. To recalculate sales, generate the SQLite database from the foundation project and pass it with `--retail-db`. Use `--render` and the presentation dependencies to regenerate visual assets. Reproducing the historical source preserves the 541,909 rows and aggregate amounts.

**Limits:** Four cases are labs. The structure of the five editable Power BI projects was checked against 141 Microsoft schemas; each case includes its data checks. IMAP, alerts, and continuous publishing are a proposed lab, not a live deployment. Check usage rights, the data contract, and fields before importing any external data.
