
import pandas as pd
import os

DATA_PATH = "data/raw/mtc_gtfs"

files = [
    "agency.txt",
    "routes.txt",
    "stops.txt",
    "trips.txt",
    "stop_times.txt",
    "calendar.txt"
]

for file in files:

    path = os.path.join(DATA_PATH, file)

    print("\n" + "=" * 60)
    print("FILE:", file)

    if os.path.exists(path):

        # Read only the first 5 rows
        df = pd.read_csv(path, nrows=5)

        print("\nFirst 5 rows:")
        print(df.to_string(index=False))

        print("\nColumn names:")
        print(df.columns.tolist())

        # Count total rows without loading the entire file
        with open(path, "r", encoding="utf-8-sig") as f:
            total_rows = sum(1 for line in f) - 1

        print("\nTotal rows:", total_rows)

    else:
        print("File not found:", path)
