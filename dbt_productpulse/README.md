# ProductPulse: TheLook cleaning views

This project creates seven BigQuery staging views in the dedicated
a `productpulse_clean` dataset in your own Google Cloud project dataset. It reads the public TheLook
tables; it never updates or deletes the source data. Each view retains source
columns and adds cleaned labels or quality flags. No rows are deliberately
discarded. Run the tests and row-count reconciliation before trusting results.

## Cleaning rules

- Order and order-item statuses have a separate lowercase, trimmed `clean_status`.
- Category, brand, traffic-source and center-name labels have trimmed `clean_` fields where applicable. Empty labels become null; original fields remain.
- Dates after the query time, impossible ordering of selected dates, negative
  prices and unidentified event users receive flags. `flag_item_created_before_order`
  identifies a timing difference for review; it is not automatically treated
  as an error.
- `is_completed_as_of_query` requires a complete status and a recorded delivery
  no later than the query time. It is a preliminary eligibility flag, not a
  final revenue definition.
- `appears_unsold_as_of_query` means the inventory record has been created by
  query time and has no sale recorded by then. It is not proof of available
  stock; returns, disposals and adjustments require further analysis.
- Flags use `CURRENT_TIMESTAMP()`, so results can change as time or source data
  changes. Record the query time and source version when reproducing results.
- Events without user IDs remain in the data and are flagged, not assigned to
  invented customers.

The views retain synthetic personal-like fields and website IP addresses from
the source. Do not publish those fields or credentials. Aggregate and review
all outputs before sharing.

## Analytical models

The analytical views are built from the staging views in the same sandbox
dataset. They do not overwrite the public source. All timestamps below are
interpreted as UTC, and query-time flags can change as time passes.

- `dim_customers`: one customer ID with registration date, country and source;
  it excludes names, email addresses and street addresses.
- `dim_products`: one product with category, brand, price and associated center.
- `fct_order_items`: one order line with its customer, product, cost and
  inventory references, recorded statuses and quality flags.
- `mart_sales_monthly`: completed item values and estimated item margins by
  order month and category. Completion requires both item and order to have a
  complete status and a delivery timestamp at or before query time. Margins
  subtract recorded inventory cost only; they are not net business profit.
  The returned share counts returned items divided by completed plus returned
  items with recorded outcomes by query time; it is not a share of all orders.
  Distinct order counts cannot be summed across categories.
- `mart_fulfillment_monthly`: recorded order statuses and average delivery
  time for completed orders with a valid shipment-to-delivery sequence.
  Processing and shipped counts are recorded statuses, not verified delays.
- `mart_customer_cohorts`: users by registration month and acquisition source,
  and the share with a completed order as of query time. Cohorts have unequal
  time to purchase; this is not causal marketing performance or ROI.
- `mart_inventory_category`: potential unsold and 180-day-old units by
  category and center. This is not confirmed stock availability.
- `mart_events_daily`: event counts and distinct sessions by day, type and
  source. Session counts cannot be summed across groups; missing user IDs are
  counted rather than imputed.

These models describe a synthetic dataset. Their business definitions are
initial working definitions, not approved metrics or findings about a real
company. Inspect test results and reconcile aggregates before any dashboard
uses them.

## Run locally

From the ProductPulse project folder:

```sh
 # Use your own application-default credentials; do not commit them.
export GOOGLE_CLOUD_PROJECT=YOUR_GOOGLE_CLOUD_PROJECT_ID
./.venv/bin/dbt run --project-dir dbt_productpulse --profiles-dir dbt_productpulse
./.venv/bin/dbt test --project-dir dbt_productpulse --profiles-dir dbt_productpulse
```

To build or test the analytical models alone, append
`--select 'path:models/marts'` to the corresponding command. Both staging and
analytical models are views, and a rebuild replaces only models owned by this
project in its configured dataset.

Each query has a 250 MB maximum billed data limit. This is a per-query guard,
not a monthly quota or spending cap. The project uses the no-billing BigQuery
sandbox, which has limits and expiration rules; its tables and views may expire
after 60 days. These views have not been approved for public deployment.
