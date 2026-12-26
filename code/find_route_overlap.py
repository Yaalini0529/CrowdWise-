
import pandas as pd
from itertools import combinations

# Load processed bus schedule
df = pd.read_csv(
    "data/processed/mtc_stop_schedule.csv",
    dtype={"route_id": str, "stop_id": str}
)

# Identify the 20 routes with the most scheduled trips
route_trips = (
    df.groupby(["route_id", "route_short_name", "route_long_name"])
    ["trip_id"]
    .nunique()
    .reset_index(name="total_trips")
)

top_routes = route_trips.nlargest(20, "total_trips")

# Collect unique stops served by each route
route_stops = {}

for _, route in top_routes.iterrows():

    route_id = route["route_id"]

    route_data = df[df["route_id"] == route_id]

    route_stops[route_id] = set(route_data["stop_id"].unique())

# Compare every pair of routes
results = []

for route_a, route_b in combinations(top_routes["route_id"], 2):

    common_stops = (
        route_stops[route_a] & route_stops[route_b]
    )

    if len(common_stops) > 0:

        name_a = top_routes.loc[
            top_routes["route_id"] == route_a,
            "route_short_name"
        ].iloc[0]

        name_b = top_routes.loc[
            top_routes["route_id"] == route_b,
            "route_short_name"
        ].iloc[0]

        results.append({
            "route_a": route_a,
            "route_b": route_b,
            "route_a_name": name_a,
            "route_b_name": name_b,
            "shared_stop_count": len(common_stops),
            "shared_stop_ids": common_stops
        })

# Sort by number of shared stops
results.sort(
    key=lambda x: x["shared_stop_count"],
    reverse=True
)

print("\nTOP ROUTE PAIRS WITH COMMON STOPS")
print("=" * 65)

# Display the top 15 pairs
for item in results[:15]:

    print(
        f"\nRoute {item['route_a_name']} "
        f"and Route {item['route_b_name']}"
    )

    print("Route IDs:", item["route_a"], item["route_b"])

    print("Shared stops:", item["shared_stop_count"])

    # Get names of shared stops
    shared_names = (
        df[df["stop_id"].isin(item["shared_stop_ids"])]
        [["stop_id", "stop_name"]]
        .drop_duplicates()
    )

    print("Common stop names:")

    print(
        shared_names.head(10).to_string(index=False)
    )

print("\nTotal route pairs sharing stops:", len(results))
