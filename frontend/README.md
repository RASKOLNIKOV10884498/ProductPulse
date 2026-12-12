# ProductPulse dashboard

This is a local, interactive dashboard for the fictional TheLook eCommerce
dataset. It contains eight sections and uses a static, aggregate BigQuery
snapshot. It does not connect to BigQuery from the browser, and it does not
refresh automatically.

## Open the dashboard

In Terminal, from the ProductPulse project folder:

```sh
cd ~/Desktop/ProductPulse/frontend
npm ci --ignore-scripts --no-audit --no-fund
python3 -m http.server 8765 --bind 127.0.0.1
```

Open `http://127.0.0.1:8765/` in a browser. Keep that Terminal window open
while using the dashboard; press Control-C there to stop the server. The server
is restricted to the frontend folder and local computer. Apache ECharts is
installed locally from the pinned npm dependency; charts do not require a CDN.

## Refresh the snapshot

With the existing local Google application credentials and the BigQuery
sandbox available, run from the ProductPulse project folder:

```sh
cd ~/Desktop/ProductPulse
./.venv/bin/python frontend/scripts/export_dashboard_data.py
node frontend/scripts/verify_snapshot.mjs
cd frontend
../.venv/bin/python -m unittest discover -s scripts -p test_frozen_models.py
node scripts/test_reconciliation.mjs
```

Then reload the dashboard in the browser. The exporter fixes one source cutoff
using BigQuery's clock and reads every TheLook source table with `FOR SYSTEM_TIME
AS OF` that same timestamp. It compiles the existing project dbt SQL against
those frozen sources and uses the same cutoff for time-dependent rules. The
model SQL is captured once per refresh and its SHA-256 is recorded in metadata.
The exporter runs independently written raw-source reconciliations and
cross-section checks before atomically replacing the dashboard snapshot. If a
query or check fails, the previous snapshot remains available. Section-only
refreshes are intentionally disabled so sections cannot silently drift apart.

Queries are dry-run and capped at 250 MB billed data per job, not per month.
Sandbox quotas and the 60-day expiration of sandbox resources still apply. A
refresh requires BigQuery and network access; viewing the saved snapshot does
not. Historical source access is limited by the source dataset's time-travel
window; the dashboard retains its own exported aggregate snapshot, not a full
copy of historical source records. A later refresh may legitimately change the
numbers because TheLook is synthetic and the public source can change.

The snapshot excludes customer names, email addresses, street addresses, IP
addresses and credentials. It contains simulated order IDs and product names
for evidence examples. Do not use this static publication approach for private
business data without an access-control and data-protection design.

The Returns section includes a jeans investigation, brand comparisons and
the earliest seven distinct returned-jeans orders per selected year. Other
items in those orders appear for context. These are examples, not a random
sample, and they contain no customer identifiers. The jeans totals are checked
against the same frozen sales cohort before the snapshot is saved.

The Sales & Products section investigates the leading category for each year,
including brand aggregates and up to six product examples. Each example uses
the earliest completed order for that product and contains no customer ID.
A full refresh includes this evidence and checks the leading-category totals
against the same frozen sales cohort.

The Customers section compares registrations with a completed order observed
at the snapshot to a 90-day cohort of registrations with full follow-up. An
order counts in the 90-day completed measure when placed after registration,
delivered before 90 days, and still recorded as complete at the snapshot; later
returns may change the current status. The examples are synthetic and selected
for illustration, without customer identifiers. A full refresh includes and
reconciles this evidence.

Marketing & Website uses the shared UTC cutoff. The dashboard groups by
session and event year, uses the first product,
cart and purchase events, and attributes a source from the first product event.
Example paths are synthetic, illustrative and exclude session and user IDs. No
missing step proves abandonment, and a purchase event is not a completed order.

Operations uses the shared UTC cutoff. It includes order-level status and age counts, completed-order
delivery interval percentiles, and three illustrative synthetic orders per year.
Age is time since order creation, not time in status or proof of an overdue
delivery; no promised delivery dates or carrier verification are available.

Inventory uses the shared UTC cutoff and no year filter. Category and center totals are reconciled against the summary before
saving. The section groups record age and shows category-by-center counts and
three synthetic item examples. A future sale timestamp remains potentially
unsold at the cutoff, but is not a forecast. Unrecorded sales and adjustments,
location, currency and summed costs must not be treated as verified stock or
financial value. The underlying source may change even for older records.

Data Quality uses the shared snapshot across all source years, with its exact
UTC cutoff shown in the section. A timestamp after the
saved cutoff can later become historical; source status and field semantics
must be checked before calling any flag an error. Example events contain no
customer or session identifiers, IP address, or page URL.

## Reading the numbers

- The Overview presents suggested management priorities with evidence, an
  action, a limitation, a source scope and the snapshot date for each department.
  The order is a review suggestion based on reliability and observed scale, not
  a measured ranking of financial impact. All department cards use the same
  source cutoff. Year filters apply only where the card says so.

- The 2025 view is the default; the current year is year-to-date. Recorded
  statuses reflect the time of export, not the end of the order year.
- Completed sales are item values where the order and item are marked complete
  and delivered by query time. Currency is unverified. Estimated product margin
  subtracts recorded inventory cost only, not all business expenses.
- Returns divide returned items by completed plus returned items; open and
  cancelled items are excluded. Recent cohorts may not have had time to return.
- Inventory and data-quality pages use the current snapshot, not the selected
  order-year filter. “Potentially unsold” does not mean verified stock on hand.
- The website path is based on first events in each session and is not proof of
  abandonment or causal conversion. Customer cohorts have unequal follow-up.
- Queries execute separately, but all read the same historical source versions
  and use the same cutoff. Source data and flags can change between refreshes.

The cleaning and model definitions live in `../dbt_productpulse/README.md`.
Each section has a decision brief calculated from the same snapshot as its
charts. Briefs give observed counts, an interpretation, a proposed action,
limitations, and model sources. They update with the year selector, except
the inventory and data-quality briefs, which cover the current full snapshot.
TheLook is synthetic: suggested actions are investigations, not measured
business outcomes or evidence of causation. Individual order examples are
illustrative and must not be treated as representative customer stories.
Nothing here has been published; review the data and security model before
sharing any future deployment.
