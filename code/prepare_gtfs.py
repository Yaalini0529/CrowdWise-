
import pandas as pd
import os

# Dataset location
DATA_PATH = "data/raw/mtc_gtfs"

# Output location
OUTPUT_PATH = "data/processed"

os.makedirs(OUTPUT_PATH, exist_ok=True)

print("Loading GTFS files...")

# Read all files
routes = pd.read_csv(
    f"{DATA_PATH}/routes.txt",
    dtype={"route_id": str}
)

trips = pd.read_csv(
    f"{DATA_PATH}/trips.txt",
    dtype={"trip_id": str, "route_id": str}
)

stops = pd.read_csv(
    f"{DATA_PATH}/stops.txt",
    dtype={"stop_id": str}
)

stop_times = pd.read_csv(
    f"{DATA_PATH}/stop_times.txt",
    dtype={"trip_id": str, "stop_id": str}
)

print("All files loaded successfully!")

# Step 1: Connect trips with routes
print("Merging trips and routes...")

trip_routes = pd.merge(
    trips,
    routes,
    on="route_id",
    how="left"
)

# Step 2: Connect stop times with trip information
print("Merging stop times...")

schedule = pd.merge(
    stop_times,
    trip_routes,
    on="trip_id",
    how="left"
)

# Step 3: Connect stop names and locations
print("Merging stop information...")

schedule = pd.merge(
    schedule,
    stops,
    on="stop_id",
    how="left"
)

# Step 4: Sort the records
schedule = schedule.sort_values(
    by=["route_id", "trip_id", "stop_sequence"]
)

# Step 5: Select useful columns
columns = [
    "route_id",
    "route_short_name",
    "route_long_name",
    "trip_id",
    "service_id",
    "direction_id",
    "stop_id",
    "stop_name",
    "stop_lat",
    "stop_lon",
    "stop_sequence",
    "arrival_time",
    "departure_time"
]

schedule = schedule[columns]

# Step 6: Save the combined dataset
output_file = f"{OUTPUT_PATH}/mtc_stop_schedule.csv"

schedule.to_csv(output_file, index=False)

print("\nPreprocessing completed!")

print("Total records:", len(schedule))
print("Total columns:", len(schedule.columns))

print("\nMissing values:")
print(schedule.isnull().sum())

print("\nFirst 10 records:")
print(schedule.head(10).to_string(index=False))

print("\nSaved dataset to:", output_file)
