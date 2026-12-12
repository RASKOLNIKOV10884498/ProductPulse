"""Read-only connection check using a capped BigQuery job."""

import os

from google.cloud import bigquery


def main():
    project = os.environ.get("GOOGLE_CLOUD_PROJECT")
    if not project:
        raise SystemExit("Set GOOGLE_CLOUD_PROJECT before running this check.")
    client = bigquery.Client(project=project, location="US")
    query = """
        select status, count(*) as order_count
        from `bigquery-public-data.thelook_ecommerce.orders`
        group by status
        order by order_count desc
    """
    config = bigquery.QueryJobConfig(maximum_bytes_billed=100_000_000)
    job = client.query(query, job_config=config)
    for row in job.result():
        print(f"{row.status}: {row.order_count}")
    print(f"Bytes processed: {job.total_bytes_processed}")


if __name__ == "__main__":
    main()
