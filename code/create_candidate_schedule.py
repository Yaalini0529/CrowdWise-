
import pandas as pd

print("Loading Chennai MTC schedule...")

df = pd.read_csv(
    "data/processed/mtc_stop_schedule.csv",
    dtype={"route_id": str},
    usecols=[
        "route_id",
        "route_short_name",
        "route_long_name",
        "trip_id",
        "stop_name",
        "stop_sequence",
        "arrival_time",
        "departure_time"
    ]
)

# Select our two candidate routes
routes = ["24072", "23919"]

df = df[df["route_id"].isin(routes)].copy()

origin = "Tambaram West Bus Stand"
destination = "Kilambakkam Bus Terminus"

# Convert GTFS time into minutes.
# This also supports hours greater than 24.
def time_to_minutes(time_string):

    hours, minutes, seconds = map(
        int, time_string.split(":")
    )

    return hours * 60 + minutes + seconds / 60


# Extract origin and destination records
origin_data = df[
    df["stop_name"] == origin
].copy()

destination_data = df[
    df["stop_name"] == destination
].copy()

# Match origin and destination within the same trip
schedule = pd.merge(
    origin_data,
    destination_data,
    on=["route_id", "trip_id"],
    suffixes=("_origin", "_destination")
)

# Ensure the bus visits the destination after the origin
schedule = schedule[
    schedule["stop_sequence_destination"]
    > schedule["stop_sequence_origin"]
].copy()

# Calculate scheduled departure, arrival and journey duration
schedule["departure_minutes"] = (
    schedule["departure_time_origin"]
    .apply(time_to_minutes)
)

schedule["arrival_minutes"] = (
    schedule["arrival_time_destination"]
    .apply(time_to_minutes)
)

schedule["journey_duration_minutes"] = (
    schedule["arrival_minutes"]
    - schedule["departure_minutes"]
)

# Select useful columns
schedule = schedule[
    [
        "route_id",
        "route_short_name_origin",
        "route_long_name_origin",
        "trip_id",
        "departure_time_origin",
        "arrival_time_destination",
        "journey_duration_minutes",
        "departure_minutes",
        "arrival_minutes"
    ]
]

schedule = schedule.rename(
    columns={
        "route_short_name_origin": "route_name",
        "route_long_name_origin": "route_description",
        "departure_time_origin": "departure_time",
        "arrival_time_destination": "arrival_time"
    }
)

# Sort by scheduled departure
schedule = schedule.sort_values("departure_minutes")

# Save the output
schedule.to_csv(
    "data/processed/candidate_bus_schedule.csv",
    index=False
)

print("\nCANDIDATE BUS SCHEDULE")
print("=" * 65)

print("Total candidate trips:", len(schedule))

print(
    schedule[
        [
            "route_name",
            "trip_id",
            "departure_time",
            "arrival_time",
            "journey_duration_minutes"
        ]
    ].head(20).to_string(index=False)
)

print("\nTrips by route:")
print(schedule.groupby("route_name")["trip_id"].nunique())

print(
    "\nSaved to data/processed/candidate_bus_schedule.csv"
)
