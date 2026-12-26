
import pandas as pd
import os

# Read only the columns we need
file_path = "data/processed/mtc_stop_schedule.csv"

print("Loading processed bus schedule...")

df = pd.read_csv(
    file_path,
    usecols=[
        "route_id",
        "route_short_name",
        "route_long_name",
        "trip_id",
        "stop_id"
    ],
    dtype={
        "route_id": str,
        "trip_id": str,
        "stop_id": str
    }
)

print("Dataset loaded!")

# Calculate route statistics
route_summary = (
    df.groupby(
        ["route_id", "route_short_name", "route_long_name"]
    )
    .agg(
        total_trips=("trip_id", "nunique"),
        total_stops=("stop_id", "nunique")
    )
    .reset_index()
)

# Sort routes by number of scheduled trips
route_summary = route_summary.sort_values(
    by="total_trips",
    ascending=False
)

# Save the summary
os.makedirs("data/processed", exist_ok=True)

route_summary.to_csv(
    "data/processed/route_summary.csv",
    index=False
)

print("\nTotal unique routes:", len(route_summary))

print("\nTop 20 routes by number of scheduled trips:\n")

print(
    route_summary.head(20).to_string(index=False)
)

print("\nRoute summary saved successfully!")
