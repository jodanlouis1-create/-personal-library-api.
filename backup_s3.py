import os
import sqlite3
import tempfile
from pathlib import Path

import boto3

DB_PATH = Path(__file__).with_name("library.db")


def backup_to_s3():
    bucket = os.getenv("LIBRARY_BUCKET")
    if not bucket:
        raise SystemExit("Set LIBRARY_BUCKET to your S3 bucket name first.")
    if not DB_PATH.exists():
        raise SystemExit("Start the API and add a book first.")

    # Take a consistent copy even if the API is still running.
    with tempfile.TemporaryDirectory() as folder:
        copy_path = Path(folder) / "library.db"
        source = sqlite3.connect(DB_PATH)
        copy = sqlite3.connect(copy_path)
        try:
            source.backup(copy)
        finally:
            copy.close()
            source.close()
        boto3.client("s3").upload_file(str(copy_path), bucket, "backups/library.db")
    print(f"Backup saved to s3://{bucket}/backups/library.db")


if __name__ == "__main__":
    backup_to_s3()
