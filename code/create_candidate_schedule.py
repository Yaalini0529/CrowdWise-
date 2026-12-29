
import pandas as pd
from datetime import datetime

# ============================================================
# STEP 1: CONFIGURATION
# ============================================================

print("Loading Chennai MTC schedule...")

service_date = "20261228"

date_object = datetime.strptime(service_date, "%Y%m%d")
day_name = date_object.strftime("%A").lower()

print("Selected service day:", day_name)

routes = ["24072", "23919"]

origin = "Tambaram West Bus Stand"
destination = "Kilambakkam Bus Terminus"


# ============================================================
# STEP 2: LOAD GTFS SCHEDULE
# ============================================================

df = pd.read_csv(
    "data/processed/mtc_stop_schedule.csv",
    dtype={
        "route_id": str,
        "service_id": str
    },
    usecols=[
        "route_id",
        "route_short_name",
        "route_long_name",
        "trip_id",
        "service_id",
        "stop_name",
        "stop_sequence",
        "arrival_time",
        "departure_time"
    ]
)

df["service_id"] = df["service_id"].str.strip()

print("GTFS schedule loaded successfully!")


# ============================================================
# STEP 3: LOAD SERVICE CALENDAR
# ============================================================

calendar = pd.read_csv(
    "data/raw/mtc_gtfs/calendar.txt",
    dtype={"service_id": str}
)

calendar["service_id"] = calendar["service_id"].str.strip()

calendar["start_date"] = (
    calendar["start_date"].astype(str).str.zfill(8)
)

calendar["end_date"] = (
    calendar["end_date"].astype(str).str.zfill(8)
)


# ============================================================
# STEP 4: IDENTIFY ACTIVE SERVICES
# ============================================================

active_services = calendar[
    (calendar[day_name] == 1) &
    (calendar["start_date"] <= service_date) &
    (calendar["end_date"] >= service_date) &
    (calendar["service_id"].isin(["Regular", "HSC"]))
]["service_id"].tolist()

print("Active service IDs:", active_services)

if not active_services:
    raise ValueError("No active services found!")


# ============================================================
# STEP 5: FILTER CANDIDATE ROUTES
# ============================================================

df = df[
    (df["route_id"].isin(routes)) &
    (df["service_id"].isin(active_services))
].copy()

print("Candidate route records loaded:", len(df))


# ============================================================
# STEP 6: EXTRACT ORIGIN AND DESTINATION
# ============================================================

origin_data = df[
    df["stop_name"] == origin
].copy()

destination_data = df[
    df["stop_name"] == destination
][
    [
        "route_id",
        "trip_id",
        "stop_sequence",
        "arrival_time"
    ]
].copy()

print("Origin records:", len(origin_data))
print("Destination records:", len(destination_data))


# ============================================================
# STEP 7: MATCH BOTH STOPS IN THE SAME TRIP
# ============================================================

schedule = pd.merge(
    origin_data,
    destination_data,
    on=["route_id", "trip_id"],
    suffixes=("_origin", "_destination")
)

schedule = schedule[
    schedule["stop_sequence_destination"] >
    schedule["stop_sequence_origin"]
].copy()

if schedule.empty:
    raise ValueError(
        "No trips found between the selected stops."
    )


# ============================================================
# STEP 8: CONVERT TIME INTO MINUTES
# ============================================================

def time_to_minutes(time_string):

    hours, minutes, seconds = map(
        int, str(time_string).split(":")
    )

    return hours * 60 + minutes + seconds / 60


# IMPORTANT:
# departure_time has no suffix because it appears
# only in the origin dataset.
#
# arrival_time has two versions because it appears
# in both origin and destination datasets.

schedule["departure_minutes"] = (
    schedule["departure_time"].apply(time_to_minutes)
)

schedule["arrival_minutes"] = (
    schedule["arrival_time_destination"].apply(
        time_to_minutes
    )
)


# ============================================================
# STEP 9: CALCULATE JOURNEY DURATION
# ============================================================

schedule["journey_duration_minutes"] = (
    schedule["arrival_minutes"] -
    schedule["departure_minutes"]
)


# ============================================================
# STEP 10: SELECT FINAL COLUMNS
# ============================================================

schedule = schedule[
    [
        "route_id",
        "route_short_name",
        "route_long_name",
        "service_id",
        "trip_id",
        "departure_time",
        "arrival_time_destination",
        "journey_duration_minutes",
        "departure_minutes",
        "arrival_minutes"
    ]
].copy()


# Rename destination arrival column
schedule = schedule.rename(
    columns={
        "arrival_time_destination": "arrival_time"
    }
)


# ============================================================
# STEP 11: SORT BY DEPARTURE TIME
# ============================================================

schedule = schedule.sort_values(
    by="departure_minutes"
).reset_index(drop=True)


# ============================================================
# STEP 12: REMOVE DUPLICATE TRIPS
# ============================================================

schedule = schedule.drop_duplicates(
    subset=["route_id", "trip_id"]
)


# ============================================================
# STEP 13: SAVE PROCESSED DATASET
# ============================================================

output_path = (
    "data/processed/candidate_bus_schedule.csv"
)

schedule.to_csv(
    output_path,
    index=False
)


# ============================================================
# STEP 14: DISPLAY RESULTS
# ============================================================

print("\n" + "=" * 65)
print("CROWDWISE - CANDIDATE BUS SCHEDULE")
print("=" * 65)

print("\nService date:", service_date)
print("Service day:", day_name)
print("Active services:", active_services)

print("\nTotal candidate trips:", len(schedule))

print("\nTrips by route:")

print(
    schedule.groupby("route_short_name")["trip_id"]
    .nunique()
)

print("\nTrips by service:")

print(
    schedule.groupby("service_id")["trip_id"]
    .nunique()
)

print("\nFirst 20 scheduled trips:")

print(
    schedule[
        [
            "route_short_name",
            "trip_id",
            "service_id",
            "departure_time",
            "arrival_time",
            "journey_duration_minutes"
        ]
    ].head(20).to_string(index=False)
)

print("\nJourney duration statistics:")

print(
    schedule["journey_duration_minutes"].describe()
)

print("\n" + "=" * 65)
print("SCHEDULE PREPROCESSING COMPLETED!")
print("=" * 65)

print("\nSaved dataset to:", output_path)
