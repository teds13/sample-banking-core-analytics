from pathlib import Path
import os
import pandas as pd
from google.cloud import bigquery

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
CREDENTIALS_PATH = BASE_DIR / os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "bq-credentials.json")

PROJECT_ID = os.getenv("GCP_PROJECT_ID", "banking-core-id")
DATASET_ID = os.getenv("BQ_DATASET_ID", "banking_core")
LOCATION = os.getenv("BQ_LOCATION", "asia-southeast2")


def main() -> None:
    # Inisialisasi client BigQuery dari file service account lokal
    client = bigquery.Client.from_service_account_json(str(CREDENTIALS_PATH))

    dataset_ref = bigquery.Dataset(f"{PROJECT_ID}.{DATASET_ID}")
    dataset_ref.location = LOCATION
    client.create_dataset(dataset_ref, exists_ok=True)

    tables = {
        "customers_dim": ("customers_dim.csv", None),
        "products_dim": ("products_dim.csv", None),
        "accounts_dim": ("accounts_dim.csv", None),
        "ledger_entries": ("ledger_entries_5000.csv", "partition_date"),
        "audit_trail": ("audit_trail.csv", "partition_date"),
    }

    for table_name, (csv_name, part_col) in tables.items():
        df = pd.read_csv(RAW_DIR / csv_name)

        # Normalisasi kolom waktu dan tanggal sebelum load ke BigQuery
        for ts_col in ("entry_timestamp", "event_timestamp"):
            if ts_col in df.columns:
                df[ts_col] = pd.to_datetime(df[ts_col])
        for date_col in ("partition_date", "join_date", "opened_date"):
            if date_col in df.columns:
                df[date_col] = pd.to_datetime(df[date_col]).dt.date

        job_config = bigquery.LoadJobConfig(
            write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE,
            autodetect=True,
        )
        if part_col:
            job_config.time_partitioning = bigquery.TimePartitioning(
                type_=bigquery.TimePartitioningType.DAY,
                field=part_col,
            )

        table_id = f"{PROJECT_ID}.{DATASET_ID}.{table_name}"
        load_job = client.load_table_from_dataframe(df, table_id, job_config=job_config)
        load_job.result()

        table = client.get_table(table_id)
        print(f"Loaded {table.num_rows} rows into {table_id}")


if __name__ == "__main__":
    main()