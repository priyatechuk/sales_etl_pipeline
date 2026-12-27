1. Business requirement
A retail company operates multiple stores across the UK. Every day, stores generate sales transaction files containing customer details, product information, quantities, prices and payment details.

The company wants to automate the following processes:-

TASk :-

1. Maintain pipeline execution logs (Start) – Keep each run record (`run_id`, start time, `RUNNING` status).
2. Support incremental processing (Select) – Identify unprocessed files/transactions so existing ones are not reprocessed.
3. Extract data from multiple CSV files – Read all selected store sales CSV files (with source metadata).
4. Clean and standardise incoming data – Trim strings, unify dates/case/payment modes, and parse types.
5. Identify and remove duplicate transactions – De-duplicate repeated transaction records.
6. Handle missing values and invalid records – Separate valid rows from missing/invalid/incomplete rows.
7. Store rejected records separately – Save invalid/incomplete rows (with reason/run info) to a separate CSV.
8. Integrate customer, product and transaction datasets – Merge transactions with customer and product datasets..
9. Calculate revenue, discounts, VAT and final sales amounts – Compute per-transaction revenue, discounts, VAT, and final sales total.
10. Generate store-wise, category-wise and daily sales reports – Produce the three summary reports, then **close the run log** (end time, counts, `SUCCESS`/`FAILED`) and **update the incremental state**.