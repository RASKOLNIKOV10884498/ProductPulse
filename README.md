# ProductPulse | E-commerce returns and sales

[**Open dashboard ↗**](https://raskolnikov10884498.github.io/ProductPulse/) · [Project guide](GUIDE.md) · [Analysis code](dbt_productpulse/models) · [GitHub checks](https://github.com/RASKOLNIKOV10884498/ProductPulse/actions/workflows/quality.yml)

BigQuery · dbt · SQL · Python · ECharts

**Which category should the returns team investigate first?** I would start with **Tops & Tees**. It had the second-highest return count in the simulated 2025 orders and a return share 3.6 percentage points above the store average.

[![ProductPulse with 2025 sales, order counts and a 28.3% return share](assets/overview.png)](https://raskolnikov10884498.github.io/ProductPulse/)

## What the numbers show

| Category | Returned items | Completed items | Return share |
| --- | ---: | ---: | ---: |
| Jumpsuits & Rompers | 24 | 44 | 35.3% |
| Tops & Tees | 267 | 571 | 31.9% |
| Jeans | 266 | 704 | 27.4% |
| **All categories** | **3,739** | **9,452** | **28.3%** |

Return share divides returned items by returned plus completed items. Jumpsuits & Rompers had a higher share, but only 68 items with either outcome. Tops & Tees had 838. I would investigate products and sizes before changing the assortment.

Select **2025** and open **Returns** to compare categories. TheLook is a simulated store. The dashboard uses a saved snapshot, so these outcomes describe the records available at the cutoff.

## How the analysis works

I connected order items, orders and browsing events in BigQuery. The dbt models keep their different levels of detail separate. Snapshot checks reconcile totals and verify customer cohorts, funnel counts and inventory groups.

[Dashboard gallery](GUIDE.md#dashboard-previews) · [Warehouse setup](BIGQUERY.md) · [Data definitions](GUIDE.md#data-and-metric-definitions) · [Frontend](frontend/README.md)

## Verify locally

With Node.js installed, check the snapshot and confirm that deliberately inconsistent inputs fail validation.

```sh
npm ci --prefix frontend --ignore-scripts --no-audit --no-fund
node frontend/scripts/verify_snapshot.mjs
node frontend/scripts/test_reconciliation.mjs
```

[Download the standalone dashboard](https://raw.githubusercontent.com/RASKOLNIKOV10884498/ProductPulse/main/docs/index.html) to explore it offline.

[Run the dashboard accessibility and keyboard checks](.github/browser/README.md)
