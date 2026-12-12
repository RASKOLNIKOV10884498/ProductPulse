# BigQuery access

The dashboard is a saved synthetic-data snapshot and does not require BigQuery access to view. To refresh, use your own Google Cloud project and application-default credentials; never commit credentials.

Set `GOOGLE_CLOUD_PROJECT` to your project ID and configure your local Google application-default credentials. The dbt profiles in this repository use that environment variable. The `productpulse-model` references in export query templates are logical placeholders recognized and expanded by the frozen model compiler; they are not your project ID.

Queries use a per-job maximum-billed-bytes limit. This is not a monthly spending cap. Check your own quotas and billing settings before running BigQuery queries. The export uses a shared historical cutoff, independently reconciles selected totals, and saves a new aggregate snapshot only after checks pass. A refresh changes `frontend/data/dashboard-data.js`; the standalone `docs/index.html` must be rebuilt separately before publishing the refreshed results.
