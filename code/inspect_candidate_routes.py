
import pandas as pd

print("Loading route data...")

df = pd.read_csv(
    "data/processed/mtc_stop_schedule.csv",
    dtype={"route_id": str, "stop_id": str},
    usecols=[
        "route_id",
        "route_short_name",
        "route_long_name",
        "trip_id",
        "stop_id",
        "stop_name",
        "stop_sequence",
        "arrival_time",
        "departure_time"
    ]
)

# Candidate routes
route_a = "24072"  # Route 91
route_b = "23919"  # Route 70V R1

def get_representative_trip(route_id):

    route_data = df[df["route_id"] == route_id].copy()

    trip_counts = route_data.groupby("trip_id").size()

    selected_trip = trip_counts.idxmax()

    trip_data = route_data[
        route_data["trip_id"] == selected_trip
    ].sort_values("stop_sequence")

    return trip_data


trip_a = get_representative_trip(route_a)
trip_b = get_representative_trip(route_b)

print("\nROUTE 91 - SAMPLE TRIP")
print("=" * 60)

print(
    trip_a[
        ["stop_sequence", "stop_name", "arrival_time"]
    ].to_string(index=False)
)

print("\nROUTE 70V R1 - SAMPLE TRIP")
print("=" * 60)

print(
    trip_b[
        ["stop_sequence", "stop_name", "arrival_time"]
    ].to_string(index=False)
)

# Compare common stops and their sequence
common = pd.merge(
    trip_a[
        ["stop_id", "stop_name", "stop_sequence", "arrival_time"]
    ],
    trip_b[
        ["stop_id", "stop_sequence", "arrival_time"]
    ],
    on="stop_id",
    suffixes=("_91", "_70V")
)

common = common.sort_values("stop_sequence_91")

print("\nCOMMON STOPS AND THEIR ORDER")
print("=" * 60)

print(
    common[
        [
            "stop_name",
            "stop_sequence_91",
            "arrival_time_91",
            "stop_sequence_70V",
            "arrival_time_70V"
        ]
    ].to_string(index=False)
)

print("\nInspection completed!")
