# ProductPulse

**An interactive business intelligence dashboard that turns simulated e-commerce data into evidence, management priorities and next steps.**

[![Live dashboard](https://img.shields.io/badge/OPEN-LIVE%20DASHBOARD-315f60?style=for-the-badge)](https://raskolnikov10884498.github.io/ProductPulse/) [![Download HTML](https://img.shields.io/badge/DOWNLOAD-STANDALONE%20HTML-776b4d?style=for-the-badge)](https://raw.githubusercontent.com/RASKOLNIKOV10884498/ProductPulse/main/docs/index.html)

### [▶ Open the live ProductPulse dashboard](https://raskolnikov10884498.github.io/ProductPulse/)

### [↓ Download the standalone HTML dashboard](https://raw.githubusercontent.com/RASKOLNIKOV10884498/ProductPulse/main/docs/index.html)

To save the HTML, right-click the download link and choose **Save Link As…**, save it with an `.html` extension, then open it in a modern browser. The file contains its charts and data and does not need a server or a BigQuery connection to view. JavaScript must be enabled.

> **Data context:** TheLook is a simulated e-commerce dataset. This dashboard is a portfolio case study, not evidence of a real company’s performance. The displayed results are a saved snapshot, not live data.

## Table of contents

- [Dashboard previews](#dashboard-previews)
- [The business question](#the-business-question)
- [Dashboard sections](#dashboard-sections)
- [How to use the dashboard](#how-to-use-the-dashboard)
- [Example insights](#example-insights)
- [Data and metric definitions](#data-and-metric-definitions)
- [Architecture](#architecture)
- [Technology](#technology)
- [Run locally](#run-locally)
- [Testing and reconciliation](#testing-and-reconciliation)
- [Limitations](#limitations)
- [Project structure](#project-structure)
- [Security and costs](#security-and-costs)

## Dashboard previews

**Executive overview** — key measures and management priorities.

![ProductPulse executive overview](assets/executive-overview.png)

**Sales and products** — evidence and a recommended action for the leading category.

![ProductPulse sales and products section](assets/sales-products.png)

**Operations** — order outcomes and a fulfillment decision brief.

![ProductPulse operations section](assets/operations.png)

## The business question

Teams often see separate reports without a clear explanation of what they mean or what to do next. ProductPulse brings departmental measures together in one view, connects selected findings to illustrative records, and presents proposed actions with the limits of the available evidence.

The aim is to support a conversation between management, sales, product, marketing, customer experience, operations, inventory and analytics teams. The recommendations are hypotheses to investigate and test—not proof that a particular change will improve a real business.

## Dashboard sections

| Section | What it helps a team investigate |
| --- | --- |
| Executive overview | Shared performance measures and suggested cross-team priorities, each with evidence, an action and a limitation. |
| Sales & products | Completed-item value, category and product concentration, estimated product margin and returns alongside sales. |
| Customers | Registration cohorts, recorded acquisition sources, completed orders and illustrative customer journeys. |
| Marketing & website | Recorded product, cart and purchase-event paths, source comparisons and illustrative sessions. |
| Operations | Order outcomes, recorded open statuses, delivery intervals and illustrative order timelines. |
| Inventory | Potentially unsold and aged records by category and distribution center, with examples to investigate. |
| Returns | Returned items, return share, category comparisons and illustrative order examples. |
| Data quality | Timestamp and identity flags, examples and definitions that help readers interpret the other sections. |

## How to use the dashboard

1. Open the [live dashboard](https://raskolnikov10884498.github.io/ProductPulse/). The default selection is the **2025** cohort.
2. Start with the executive overview to review the proposed priorities and supporting evidence.
3. Select a section in the left navigation to explore a department’s measures, examples and proposed actions.
4. Use **Order year** to change the relevant cohort. Marketing uses event year and customers use registration year. Inventory and data quality cover the snapshot as a whole, so the selector is disabled on those pages.
5. Expand example records for context. They are illustrative simulated examples, not representative customer stories or proof of cause.

The saved snapshot uses a shared source cutoff of **December 12, 2026, 10:47:35 UTC**. Results change only when a new validated snapshot is exported and the published dashboard is updated.

## Example insights

These examples use the 2025 selection and the saved synthetic snapshot:

- **Returns:** 3,739 returned items and 9,452 completed items give a 28.3% return share among those outcomes. Investigate products and collect return reasons before changing fit or descriptions; the data does not say why returns occurred.
- **Operations:** 13,184 of 26,283 orders are recorded as processing or shipped. Reconcile a sample against warehouse and carrier records before treating any as late: a recorded status is not proof of delay.
- **Marketing:** 100,707 sessions recorded a product event, 69,250 matched the product-to-cart sequence and 37,887 matched the full recorded first-event sequence. Validate tracking before testing a journey change; a missing event does not prove abandonment.
- **Data quality:** 102,446 of 181,466 item records have an item timestamp before the order timestamp. Confirm the meaning of those timestamps before classifying the records as errors.

## Data and metric definitions

The source is [TheLook eCommerce public dataset](https://console.cloud.google.com/marketplace/product/bigquery-public-data/thelook-ecommerce), a synthetic retail dataset available through BigQuery. ProductPulse uses orders, order items, users, products, inventory items, distribution centers and website events.

- **Completed sales value:** sum of qualifying completed-item prices for orders delivered by the snapshot; the currency is unverified.
- **Return share:** returned items divided by returned plus completed items. Open and cancelled items are excluded.
- **Estimated product margin:** completed-item value less recorded inventory cost only; it is not net profit.
- **Recorded open status:** orders marked processing or shipped at the snapshot, not confirmed overdue orders.
- **Potentially unsold:** inventory records without a sale recorded by the cutoff, not verified physical stock on hand.
- **Website path:** a sequence of first recorded events within a session, not proof of a customer's full journey or a completed order.

Different measures use different units and cohorts; percentages and counts should only be compared when their definitions and time periods match.

## Architecture

```mermaid
flowchart LR
  A[TheLook public data in BigQuery] --> B[dbt staging and analytical models]
  B --> C[Python snapshot export and reconciliation]
  C --> D[Saved aggregate snapshot]
  D --> E[Standalone HTML dashboard]
  E --> F[GitHub Pages]
```

The exporter compiles project models against one BigQuery historical source cutoff, performs checks and writes a saved aggregate snapshot. The browser reads embedded data and renders charts; it does not connect to BigQuery. GitHub Pages serves the static dashboard. Refreshing data and rebuilding the standalone file are separate steps; the live site does not refresh automatically.

## Technology

| Layer | Tools |
| --- | --- |
| Source and modelling | Google BigQuery, SQL, dbt |
| Snapshot and validation | Python, JavaScript, automated reconciliation checks |
| Dashboard | HTML, CSS, JavaScript, Apache ECharts |
| Development and delivery | VS Code, Docker, Docker Compose, GitHub, GitHub Pages |

## Run locally

The simplest route is to [download the HTML file](https://raw.githubusercontent.com/RASKOLNIKOV10884498/ProductPulse/main/docs/index.html) and open it. No installation is needed to view the saved snapshot.

For dashboard source development, see [frontend/README.md](frontend/README.md). For the dbt models see [dbt_productpulse/README.md](dbt_productpulse/README.md). [BIGQUERY.md](BIGQUERY.md) explains how to use your own Google Cloud project and the constraints on refreshing. Never commit credentials.

## Testing and reconciliation

The snapshot validator checks matching cutoffs, selected cross-section totals, cohort and funnel boundaries, inventory group totals, example-record rules and prohibited sensitive fields. Separately written source checks were recorded as passed when this snapshot was generated.

A manually triggered GitHub Actions workflow tests dashboard navigation, charts and selected cross-section figures across available years. The initial checks passed on Ubuntu with Chromium and Firefox and on Windows Server with Chrome and Edge. See [Actions](../../actions) for current results. The browser tests use a temporary local server; they do not establish direct-file behavior on every operating system or browser.

## Limitations

- TheLook is fictional. Findings and recommendations are demonstrations, not measured real-world impact.
- A correlation or missing event does not establish causation, abandonment or a delivery failure.
- Examples were selected to explain records; they are not random samples.
- Open order statuses, potentially unsold inventory and future-dated timestamps require interpretation and verification.
- Currency, complete costs, return reasons and marketing spend are unavailable or unverified. Sales value is not profit or ROI.
- Cohorts have different follow-up windows; current statuses are observed at the snapshot, not necessarily at the end of the selected year.
- The dashboard is static. It will not update unless the data export and publication process is run again.

## Project structure

```text
ProductPulse/
├── docs/                    # Standalone dashboard published by GitHub Pages
├── frontend/                # Dashboard source, saved snapshot and export checks
├── dbt_productpulse/        # Staging, analytical models and dbt tests
├── checks/                  # BigQuery connection checks
├── tests/browser/           # Cross-platform browser tests
├── .github/workflows/       # Manually triggered browser checks
├── BIGQUERY.md              # BigQuery setup and refresh notes
└── Dockerfile, compose.yaml # Reproducible development environment
```

## Security and costs

The published snapshot excludes names, email addresses, street addresses, IP addresses, customer/session identifiers and credentials. It contains synthetic example order and inventory identifiers. Raw staging models may expose personal-like source fields and must not be published as raw data.

GitHub Pages is used for the public static site. Viewing it does not query BigQuery. Refresh queries have per-job byte limits, but those are not monthly cost caps; review your own BigQuery quotas and billing before running them. The browser workflow is manual, so changes do not automatically start test jobs.
