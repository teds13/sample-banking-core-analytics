from pathlib import Path
import os
from google.cloud import bigquery

BASE_DIR = Path(__file__).resolve().parent.parent
SQL_PATH = BASE_DIR / "sql" / "reconcile_ledger.sql"
OUT_PATH = BASE_DIR / "data" / "banking_joined_sample.csv"
CREDENTIALS_PATH = BASE_DIR / os.getenv("GOOGLE_APPLICATION_CREDENTIALS", "bq-credentials.json")


def main() -> None:
    # Baca kueri SQL dari folder sql agar terpisah dari logika Python
    query = SQL_PATH.read_text(encoding="utf-8")

    client = bigquery.Client.from_service_account_json(str(CREDENTIALS_PATH))
    df = client.query(query).to_dataframe()

    print(df.head(10).to_string(index=False))
    df.to_csv(OUT_PATH, index=False)
    print(f"Saved {len(df)} rows to {OUT_PATH}")


if __name__ == "__main__":
    main()