[← Project overview](README.md)

![ProductPulse](https://raw.githubusercontent.com/RASKOLNIKOV10884498/RASKOLNIKOV10884498/main/assets/ProductPulse.png)

# ProductPulse | E-commerce analytics

[![Snapshot checks](https://github.com/RASKOLNIKOV10884498/ProductPulse/actions/workflows/quality.yml/badge.svg)](https://github.com/RASKOLNIKOV10884498/ProductPulse/actions/workflows/quality.yml)

[**Explore the dashboard**](https://raskolnikov10884498.github.io/ProductPulse/) · [See the SQL models](dbt_productpulse/models) · [Inspect the checks](.github/workflows/quality.yml) · [Download standalone HTML](https://raw.githubusercontent.com/RASKOLNIKOV10884498/ProductPulse/main/docs/index.html)

**Which products deserve a closer look at returns?** In the 2025 selection, 3,739 items were returned and 9,452 were completed. That puts the return share at **28.3% of items with either outcome**. Including items still in transit would change the denominator before we know their outcome.

I used BigQuery and dbt to connect orders, items and browsing events, then built an interactive dashboard with JavaScript and ECharts. To explore the finding, select **2025** and compare return shares alongside item counts. A product with one return in two sales deserves a different level of confidence than one with 500 in 1,000.

> TheLook simulates an online store. The dashboard uses a saved snapshot and opens without a BigQuery account. To use it offline, save the standalone link as an HTML file and open it with JavaScript enabled.

## Table of contents

- [Dashboard previews](#dashboard-previews)
- [Project at a glance](#project-at-a-glance)
- [The business question](#the-business-question)
- [Dashboard sections](#dashboard-sections)
- [How to use the dashboard](#how-to-use-the-dashboard)
- [Example insights](#example-insights)
- [The dataset and how records connect](#the-dataset-and-how-records-connect)
- [Cleaning and modelling](#cleaning-and-modelling)
- [From question to dashboard: the full process](#from-question-to-dashboard-the-full-process)
- [Calculations: definitions and worked examples](#calculations-definitions-and-worked-examples)
- [Department investigations: evidence, examples and actions](#department-investigations-evidence-examples-and-actions)
- [Reading the executive overview](#reading-the-executive-overview)
- [Data and metric definitions](#data-and-metric-definitions)
- [Architecture](#architecture)
- [Technology](#technology)
- [Download and open the HTML file](#download-and-open-the-html-file)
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

## Project at a glance

**ProductPulse is an end-to-end analytics case study**: it takes simulated retail records, prepares them with SQL and dbt, reconciles a saved BigQuery snapshot, and presents the results in an interactive dashboard. The goal is to help a manager move from a metric to a specific question, an example to inspect, and a sensible next action.

| Question | Answer |
| --- | --- |
| Who is it for? | Executives and the sales, product, customer, marketing, operations, inventory and analytics teams. |
| What problem does it address? | Business metrics can be scattered across teams and presented without context, supporting evidence or a clear action. |
| What is delivered? | A public dashboard, a downloadable standalone HTML file, analytical models, snapshot export and checks, and browser tests. |
| Where does the data come from? | TheLook eCommerce, a fictional retail dataset available as a BigQuery public dataset. |
| Is it live? | The website displays a saved snapshot. It changes only after a new snapshot is prepared and published. |
| What can it prove? | It demonstrates an analytical workflow and possible business investigations; it does not prove the impact of a management decision. |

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

## The dataset and how records connect

TheLook represents an online retailer using seven source tables. ProductPulse uses their relationships to trace recorded activity and to aggregate results for different teams.

| Source | What a record represents | How it helps the analysis |
| --- | --- | --- |
| `users` | A simulated user and registration details. | Groups customers by registration period and recorded acquisition source. |
| `orders` | An order and its recorded status and timestamps. | Connects a customer to an order and supports order-level operations measures. |
| `order_items` | An item within an order. | Connects the order to a product and inventory record and supports item-level sales and returns. |
| `products` | A product and its attributes. | Adds category, brand and product context to item results. |
| `inventory_items` | An individual inventory record. | Adds recorded cost and distribution-center information; helps examine potential unsold and aged records. |
| `distribution_centers` | A distribution center. | Gives location context to inventory records. |
| `events` | A recorded website event. | Supports event counts and a first-event product, cart and purchase path grouped by session and event year. |

A typical order path is **user → order → order item → product and inventory item → distribution center**. An order can contain more than one item, so an order count and an item count answer different questions. Website events provide a separate view of recorded activity; a website purchase event is not automatically a completed order.

## Cleaning and modelling

1. **Stage the sources.** dbt staging models expose the source records and add cleaned labels, statuses and quality flags. The models retain flagged records instead of silently discarding them.
2. **Build reusable models.** Product and customer dimensions add context. The order-item fact model joins items to orders, products and inventory. Monthly sales and fulfillment, customer cohort, inventory and event models make recurring calculations easier to review.
3. **Apply consistent definitions.** For example, a completed item requires qualifying recorded item and order statuses and a delivery by the cutoff. Returns, open statuses and future-dated records are treated separately.
4. **Freeze and reconcile the snapshot.** The Python exporter uses one historical source cutoff and compiles model SQL against it. It checks selected aggregates against independently written source queries and checks related sections before saving the output.
5. **Publish the presentation.** The dashboard reads the embedded saved data, applies the chosen year or cohort and renders the executive and department views. The public site does not query the source directly.

This is a point-in-time analytical view: it describes what the saved records show at the cutoff, not the exact state at the end of each selected year. See [dbt model details](dbt_productpulse/README.md) and the [dashboard implementation notes](frontend/README.md).

## From question to dashboard: the full process

ProductPulse was developed around a practical question: **how can several departments use the same retail data to decide what to investigate and improve?** The result is an analytical case study, not a system that has been proven to improve a real company's productivity. Its process is as important as its final charts.

### 1. Explore and understand the source

TheLook contains simulated customers, orders, order items, products, inventory, distribution centers and website events. Exploration means checking the available fields and relationships, counting records, reviewing statuses and dates, and looking for missing or unusual values before deciding what a metric can mean. The source is synthetic, so its patterns may reflect the way it was generated.

The grain—the thing counted by one row—matters throughout. An **order** can contain multiple **order items**; a **user** can place multiple orders; an inventory record is not the same thing as a product; and website **events** and **sessions** are not unique customers. Adding counts across categories or tables without checking their grain can double-count activity.

### 2. Standardize and flag the data

The dbt staging models preserve source records and add analytical fields. Order and item statuses are trimmed and converted to lowercase; text labels such as category, brand and traffic source are trimmed, with empty values handled as missing. Source timestamps and statuses remain available for inspection.

Quality flags identify conditions such as an item timestamp preceding its order, a lifecycle date later than the cutoff, a negative price or an event without a user ID. A flag records an observation for review: an anonymous event may be normal, a future timestamp may represent a scheduled event, and two timestamps may describe different business processes. The project does not automatically delete those records or claim every flag is an error.

### 3. Model business-ready views

The staging models feed reusable dimensions and facts. `dim_customers` holds selected registration and acquisition attributes; `dim_products` holds product context; and `fct_order_items` joins each order line to its order, product and inventory record. Left joins keep the item as the starting grain and allow missing relationships to be flagged rather than silently treated as valid.

The marts summarize data for recurring questions: `mart_sales_monthly` by order month and category; `mart_fulfillment_monthly` by order month; `mart_customer_cohorts` by registration month and source; `mart_inventory_category` by category and associated center; and `mart_events_daily` by event date and type. Separate investigation queries provide evidence and selected examples for the dashboard's deeper department sections.

### 4. Establish one analysis cutoff

The exporter obtains a BigQuery source cutoff and reads the source tables using BigQuery historical reads at that same timestamp. It compiles the dbt model definitions into the queries, replacing the model's time-sensitive clock with the cutoff. This matters because an order can be open at one moment and returned or completed later: using different source times for different sections could produce contradictory numbers.

The snapshot displayed here has a cutoff of **December 12, 2026, 10:47:35 UTC**. A 2025 result means a **2025 cohort observed at that 2026 cutoff**. It is not a reconstruction of what was known on December 31, 2025. Historical source availability is limited by BigQuery's time-travel window; the exported dashboard keeps its own aggregate snapshot, not a complete historical source copy.

### 5. Validate before saving

The export performs dry runs and applies a per-job byte cap, compiles the models against frozen sources, builds department evidence, and compares selected totals with independently written source checks. The validator checks shared cutoffs, selected cross-section totals, relationships between funnel steps and cohorts, inventory group totals, example conditions and prohibited fields. The candidate snapshot is checked before replacing the existing one; a failed check should leave the previous snapshot in place.

These checks increase confidence in the defined measures; they do not prove that a source timestamp has the intended business meaning or that a recommendation will cause a result. Changes to data, definitions or source history can legitimately change a later snapshot.

### 6. Turn evidence into a decision brief

Each department's section moves through **what was observed → why it may matter → a proposed action → what cannot be concluded**. The executive overview brings the signals together and links back to the underlying sections. Its suggested order is a review sequence based on data reliability and observed scale, not a measured ranking of financial impact.

### 7. Deliver a static dashboard

The browser displays the exported data, updates calculations for the selected year and renders charts locally with ECharts. The standalone HTML includes its styles, scripts, chart library and saved data. GitHub Pages serves the same type of static artifact; visitors do not submit BigQuery queries. Refreshing the data and updating the published standalone file require a separate workflow and review.

## Calculations: definitions and worked examples

Unless otherwise stated, these examples use the **2025 selection**, with statuses observed at the shared December 2026 cutoff. Values are rounded for display. Recorded money values have **unverified currency** and should not be described as dollars, refunds or profit.

| Measure | Calculation | Worked result and interpretation |
| --- | --- | --- |
| Completed sales value | Sum recorded sale prices of items that qualify as completed and delivered by the cutoff. | 563,512.91 for the 2025 order cohort. Returned and open items are not counted as completed sales. |
| Completed orders | Count qualifying completed orders, at the **order** grain. | 6,536 orders. This is different from 9,452 completed items because an order can have multiple items. |
| Average order value | Completed-item sales value ÷ completed orders. | 563,512.91 ÷ 6,536 = **86.22**. It uses completed-item value and completed-order count under the project's definitions. |
| Return share | Returned items ÷ (returned items + completed items) × 100. | 3,739 ÷ (3,739 + 9,452) = **28.3%**. Open and cancelled items are excluded, so this is not the share of all ordered items. |
| Year-over-year value change | (Selected-year completed value ÷ prior-year completed value − 1) × 100. | (563,512.91 ÷ 407,740.23 − 1) × 100 = **38.2%** versus 2024. Both years' outcomes are observed at the same snapshot, not their respective year ends. |
| Estimated product margin | Sum qualifying item sale price minus recorded inventory cost. | The 2025 dashboard shows 292,392.64. Missing costs can affect this sum; it excludes shipping, wages, marketing and other expenses and is not net profit. |
| Open-status share | Processing or shipped orders ÷ orders created in the cohort × 100. | (5,285 + 7,899) ÷ 26,283 = **50.2%**. This is a recorded-status share, not a verified late-delivery rate. |
| Website path | Count sessions with a first product event, then count those whose first cart follows it, then those whose first purchase follows the cart. | 69,250 ÷ 100,707 = **68.8%** reached the recorded cart step; 37,887 ÷ 69,250 = **54.7%** reached the recorded purchase step among those with a product-to-cart path. |
| Aged share | Potentially unsold records created at least 180 days before the snapshot ÷ potentially unsold records × 100. | 286,674 ÷ 310,104 = **92.4%**. This is record age, not confirmed time on a warehouse shelf. |
| Quality flag share | Flagged records ÷ records checked in the same source table × 100. | 102,446 ÷ 181,466 = **56.5%** of order-item records have an item timestamp before the order timestamp. The figure is a flag rate, not a confirmed error rate. |

**Delivery time** is calculated from order creation to delivery for completed orders with a valid chronological shipment-and-delivery sequence. The dashboard combines monthly means weighted by their valid order counts, giving approximately **3.99 days** for 2025; because the model rounds monthly means, the combined display can differ slightly from a mean computed on unrounded individual intervals. The detailed operations investigation also shows a median of approximately **4.00 days** and a 90th percentile of approximately **6.23 days** for its valid completed-order cohort. These measures exclude open and returned orders and do not measure performance against a delivery promise.

**Customer follow-up requires care.** A customer is eligible for the 90-day view only after a full 90 days have elapsed between registration and the snapshot. The completed-within-90 measure requires an order placed after registration, delivered before the 90-day boundary and still recorded as complete at the snapshot. A later return can change current status. It is a cohort measure, not a measure of retention or churn.

## Department investigations: evidence, examples and actions

The examples below are selected synthetic records, not random samples. An individual order or session illustrates what the fields say; it cannot establish why a customer behaved a certain way. Actions are proposals for management to investigate, not completed work or measured savings.

### Sales and product: where is completed value concentrated?

**Evidence.** Outerwear & Coats leads the 2025 completed-item categories with **74,525.11** in value from **485 completed items**. Dividing 74,525.11 by the overall 563,512.91 gives **13.2%** of completed-item value. The same category also has **177 returned items**: 177 ÷ (177 + 485) = **26.7%** among its completed-or-returned items. Looking at sales and returns together avoids treating recorded completed sales as the whole product story.

**Example.** The product *Darla* has two completed items and 1,998.00 in recorded completed value. One example is simulated order **3759**, placed March 3 and delivered March 5, 2025, with item value 999.00. Its item-creation timestamp is flagged as preceding the order; the timestamp meaning needs checking. Two items and one illustrated order are too little to establish a reliable product trend.

**Management action.** Sales and product should review the leading category's product and brand mix alongside returns. Inventory should verify availability and replenishment records before increasing purchases. If a focused product change is justified, test it with a comparable baseline and monitor completed sales and returns together. The data does not reveal unmet demand, customer preferences, full costs or the cause of the category's rank.

### Returns: what should the team investigate first?

**Evidence.** Across 2025, **3,739 of 13,191** items with either a completed or returned outcome were returned: **28.3%**. The deeper jeans investigation records **2,771** jeans items in total, including **266 returned** and **704 completed**. Its settled-outcome return share is 266 ÷ (266 + 704) = **27.4%**; the other **1,801** items are outside that denominator. It is not correct to divide 266 by all 2,771 and call the result the same metric.

**Example.** Simulated order **10102** contains a returned Volcom Kinkade jean: ordered January 1, delivered January 5 and marked returned January 6, 2025. Its item creation timestamp is flagged as earlier than the order. The timestamps show a recorded sequence; they do not explain the return reason or establish whether the return timestamp represents a request, shipment or receipt.

**Management action.** The returns and product teams should collect item-level reasons and review high-volume brands or products; the data team should verify lifecycle timestamp meanings. If evidence supports a recurring issue, test a narrow change such as clearer sizing guidance, then compare returns and completed sales over equal follow-up windows. The recorded returned value is not a verified refund or loss.

### Customers: what happens after registration?

**Evidence.** The 2025 cohort contains **12,268 registrations**. By the snapshot, **3,348** had at least one order recorded complete: 3,348 ÷ 12,268 = **27.3%**. All 12,268 had a full 90-day observation window. Of those, **2,440** placed an order within 90 days (**19.9%**) and **600** had an order delivered within 90 days and still recorded complete at the snapshot (**4.9%**). The two outcomes answer different questions; current status can change after a later return.

**Example.** One synthetic Search-source journey registered January 2, placed order **81345** on March 15 and had it delivered March 16, 2025. Another selected journey registered January 1 and has no recorded order through the cutoff. A third has returned order **98000**, placed June 23 and marked returned July 1. None of these isolated journeys tells us the person's intent or proves a channel caused an outcome.

**Management action.** Customer and product teams can map the steps from registration to first completed order and investigate friction with suitable research. Marketing should compare similar registration periods and follow-up windows, rather than infer ROI from source labels. Test a specific onboarding change against a control and track first completed orders, later purchases and returns.

### Marketing and website: what does the recorded path show?

**Evidence.** For 2025, **100,707 sessions** had a product event; **69,250** matched the recorded product-to-cart sequence; **37,887** matched product-to-cart-to-purchase. The full-path count is **37.6%** of product sessions. These are first-event sequences grouped by session and event year, with source taken from the first product event. They are not a verified checkout conversion rate or a count of unique customers.

**Three example paths.** One Organic-source example records product at **01:56:44 UTC**, cart at **01:57:12** and purchase at **01:57:15** on January 1, 2025. An Email-source example records product and cart but no purchase in the selected session. A Facebook-source example records a product event but no cart or purchase in that session. The latter two paths do not prove the visitor abandoned a purchase; tracking gaps or activity in another session may explain a missing step.

**Management action.** First check event collection, identity coverage, consent and event definitions. Then test one specific journey improvement against comparable traffic and look at independently verified completed orders as well as recorded event paths. Marketing spend is not available, so these figures do not establish campaign ROI.

### Operations: which statuses deserve a check?

**Evidence.** Of **26,283** orders created in 2025, **5,285** are recorded processing and **7,899** shipped at the snapshot: **13,184**, or **50.2%**, in those two recorded statuses. The analysis counts all 13,184 as at least 90 days since order creation at the cutoff. That is not time spent in the status, a promised delivery date or proof that any order is delayed.

**Examples.** Simulated order **35968** was placed January 1 and delivered January 6, 2025. Order **99694** was created January 1 and remains recorded processing without shipment or delivery dates. Order **3997** was created January 1, marked shipped January 2 and has no delivery date in the example. Each suggests a different verification question, but the source does not confirm what occurred in the warehouse or with the carrier.

**Management action.** Reconcile a sample of open statuses with warehouse, carrier and delivery records; confirm whether the system failed to update or the order still needs attention. Establish a definition of an exception using a real promised date before reporting a delay rate. Monitor valid delivery intervals separately from open statuses.

### Inventory: where should a stock check begin?

**Evidence.** The all-years snapshot contains **489,990 inventory records** created by the cutoff. **310,104** had no sale recorded by then and are classified as potentially unsold. Of those, **286,674**, or **92.4%**, were created at least 180 days before the cutoff. Category and center groupings indicate where to start checking records, but they do not verify physical quantity, current location or asset value.

**Three record examples.** Record **194984** has a 2020 creation date and no recorded sale by the cutoff. Record **49067** was created on the snapshot date and has a sale timestamp on the following day, so it is still counted as potentially unsold *at the cutoff*. Record **113768** has a sale recorded by the cutoff and is outside that unsold count. These selected records illustrate the as-of rule, not typical stock conditions.

**Management action.** Sample high-volume category-and-center groups, check physical stock and reconcile disposals, transfers and delayed sale records. Only after verifying quantity, location and economics should the team consider a transfer, markdown or correction. A future-dated sale is not a forecast.

### Data quality: can the other teams trust the definitions?

**Evidence.** **102,446 of 181,466** item records have an item-creation timestamp before the linked order timestamp (**56.5%**). Across all source years, **1,124,739 of 2,427,330** website events have no user ID (**46.3%**). The source also contains **1,332** order delivery timestamps and **1,580** website event timestamps after the saved cutoff. Counts come from different tables and may overlap; adding them would not give a count of distinct bad records.

**Examples.** Item **144592** for order **99694** has an item creation timestamp before the order timestamp. Order **86998** has a delivery timestamp later than the saved cutoff. Event **1383165** is recorded without a user ID, and event **1070171** has a timestamp after the cutoff. A timestamp that was future-dated at the cutoff can become historical later; missing identity may be expected for anonymous browsing.

**Management action.** Data owners should document what each timestamp represents and how anonymous traffic is expected to appear. The analytics team should assess which metrics are affected, keep flags visible and refine tests after confirming source behavior. Compare the same flag definitions at subsequent snapshots rather than assuming the flags are corrections already made.

## Reading the executive overview

The overview connects these findings for management: validate data foundations, investigate return volume, reconcile open statuses, check aging inventory records, review the leading category, examine the first 90 days after registration and validate the website journey. Each card includes a scope and limitation. Inventory and data-quality cards use the all-years snapshot; sales, returns and operations use order cohorts; customers use registration cohorts; marketing uses event year. Different units and denominators should not be compared as if they describe the same population.

A practical management sequence is to assign an owner to each investigation, verify the underlying records and definitions, choose one testable change, and agree on a baseline and follow-up period. ProductPulse presents the evidence and suggested next steps; it does not record that these actions have been executed.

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

| Technology | Its role in ProductPulse |
| --- | --- |
| **TheLook and BigQuery** | Provide the simulated retail source tables and the query environment. The exporter uses BigQuery's historical source reads to align the snapshot cutoff. |
| **SQL** | Defines joins, transformations, measures and checks over the source records. |
| **dbt** | Organizes staging, dimension, fact and analytical models and associated data tests. The dashboard exporter compiles these definitions for its frozen-source queries. |
| **Python 3.13** | Supports the project environment, source access, snapshot export, reconciliation and validation. Dependencies are pinned in the project lock file. |
| **HTML, CSS and JavaScript** | Structure and style the dashboard and control its section navigation, year selection, evidence cards and displayed calculations. |
| **Apache ECharts** | Draws interactive charts from the saved snapshot; the standalone HTML includes the chart library. |
| **Docker and Docker Compose** | Define a repeatable development environment. Docker is not required to open the published dashboard. |
| **VS Code** | Development environment used to work with the project files. |
| **GitHub and GitHub Pages** | Host the repository and serve the public static dashboard. GitHub Actions runs automatic snapshot checks and manually triggered browser checks. |
| **DuckDB and dbt-duckdb** | Included in the pinned development dependencies; the published dashboard snapshot described here was sourced through BigQuery. |

## Download and open the HTML file

1. Right-click [Download the standalone dashboard HTML](https://raw.githubusercontent.com/RASKOLNIKOV10884498/ProductPulse/main/docs/index.html) and choose **Save Link As…** or **Save linked file as…**.
2. Save the file somewhere easy to find, such as your Desktop. Use a filename ending in `.html`, for example `ProductPulse.html`.
3. Double-click the saved file. If your computer asks which application to use, choose a modern browser such as Chrome, Edge, Firefox or Safari.
4. Make sure JavaScript is enabled. Use the navigation and year selector to explore the saved results.

The downloaded file includes the dashboard's styles, chart library and saved data. It does not need a server, a Google account or a BigQuery connection for viewing. The automated Windows and Linux checks used a temporary local server; direct-file behavior has not been verified on every browser and operating system. If a browser opens the link as text, save the link to a file first instead of viewing the raw link in the browser.

## Run locally

The simplest route is to [download the HTML file](https://raw.githubusercontent.com/RASKOLNIKOV10884498/ProductPulse/main/docs/index.html) and open it. No installation is needed to view the saved snapshot.

For dashboard source development, see [frontend/README.md](frontend/README.md). For the dbt models see [dbt_productpulse/README.md](dbt_productpulse/README.md). [BIGQUERY.md](BIGQUERY.md) explains how to use your own Google Cloud project and the constraints on refreshing. Never commit credentials.

## Testing and reconciliation

The snapshot validator checks matching cutoffs, selected cross-section totals, cohort and funnel boundaries, inventory group totals, example-record rules and prohibited sensitive fields. Separately written source checks were recorded as passed when this snapshot was generated.

[Snapshot checks](.github/workflows/quality.yml) run on pull requests and pushes to main without warehouse credentials. They test how the SQL captures a consistent point in time, compare totals across dashboard sections and check for sensitive fields. The [negative tests](frontend/scripts/test_reconciliation.mjs) also introduce deliberate errors to verify that validation catches them.

A manually triggered GitHub Actions workflow tests dashboard navigation, charts and selected cross-section figures across available years. The initial checks passed on Ubuntu with Chromium and Firefox and on Windows Server with Chrome and Edge. See [Actions](https://github.com/RASKOLNIKOV10884498/ProductPulse/actions) for current results. The browser tests use a temporary local server; they do not establish direct-file behavior on every operating system or browser.

## Limitations

- TheLook is fictional. Findings and recommendations are demonstrations, not measured real-world impact.
- A correlation or missing event does not establish causation, abandonment or a delivery failure.
- Examples were selected to explain records; they are not random samples.
- Open order statuses, potentially unsold inventory and future-dated timestamps require interpretation and verification.
- Currency, complete costs, return reasons and marketing spend are unavailable or unverified. Sales value is not profit or ROI.
- Cohorts have different follow-up windows; current statuses are observed at the snapshot, not necessarily at the end of the selected year.

## Project structure

```text
ProductPulse/
├── docs/                    # Standalone dashboard published by GitHub Pages
├── frontend/                # Dashboard source, saved snapshot and export checks
├── dbt_productpulse/        # Staging, analytical models and dbt tests
├── checks/                  # BigQuery connection checks
├── tests/browser/           # Cross-platform browser tests
├── .github/workflows/       # Automatic snapshot checks and manual browser tests
├── BIGQUERY.md              # BigQuery setup and refresh notes
└── Dockerfile, compose.yaml # Reproducible development environment
```

## Security and costs

The published snapshot excludes names, email addresses, street addresses, IP addresses, customer/session identifiers and credentials. It contains synthetic example order and inventory identifiers. Raw staging models may expose personal-like source fields and must not be published as raw data.

GitHub Pages is used for the public static site. Viewing it does not query BigQuery. Refresh queries have per-job byte limits, but those are not monthly cost caps; review your own BigQuery quotas and billing before running them. The browser workflow is manual, so changes do not automatically start test jobs.
