
import pandas as pd
import numpy as np

print("Loading CrowdWise candidate bus schedule...")

# --------------------------------------------------
# 1. LOAD THE REAL GTFS SCHEDULE
# --------------------------------------------------

input_path = "data/processed/candidate_bus_schedule.csv"

df = pd.read_csv(input_path)

if df.empty:
    raise ValueError("Candidate bus schedule is empty!")

print("Candidate trips loaded:", len(df))

# --------------------------------------------------
# 2. SIMULATION SETTINGS
# --------------------------------------------------

BUS_CAPACITY = 50  # Illustrative assumption, not verified MTC data

rng = np.random.default_rng(42)

# --------------------------------------------------
# 3. IDENTIFY PEAK AND NON-PEAK HOURS
# --------------------------------------------------

def get_time_period(total_minutes):

    minutes_in_day = total_minutes % 1440
    hour = minutes_in_day // 60

    if 7 <= hour < 10:
        return "Morning Peak"

    elif 16 <= hour < 20:
        return "Evening Peak"

    else:
        return "Non Peak"


df["time_period"] = df["departure_minutes"].apply(get_time_period)

# --------------------------------------------------
# 4. GENERATE SIMULATED BUS OCCUPANCY
# --------------------------------------------------

simulated_occupancy = []

for _, row in df.iterrows():

    period = row["time_period"]
    route = str(row["route_short_name"])

    # Higher expected occupancy during peak hours
    if period == "Morning Peak":
        average_occupancy = 35

    elif period == "Evening Peak":
        average_occupancy = 38

    else:
        average_occupancy = 18

    # Small route-specific variation
    if route == "91":
        average_occupancy += 2

    elif route == "70V R1":
        average_occupancy += 4

    occupancy = rng.normal(
        loc=average_occupancy,
        scale=8
    )

    occupancy = int(np.clip(
        round(occupancy),
        0,
        BUS_CAPACITY
    ))

    simulated_occupancy.append(occupancy)

df["simulated_occupancy_before"] = simulated_occupancy

# --------------------------------------------------
# 5. GENERATE SIMULATED PASSENGER DEMAND
# --------------------------------------------------

demand_values = []

for period in df["time_period"]:

    if period in ["Morning Peak", "Evening Peak"]:
        demand = rng.poisson(16)

    else:
        demand = rng.poisson(8)

    demand = int(np.clip(demand, 1, 25))

    demand_values.append(demand)

df["simulated_passenger_demand"] = demand_values

# --------------------------------------------------
# 6. CALCULATE AVAILABLE CAPACITY AND BOARDING
# --------------------------------------------------

df["simulated_available_capacity"] = (
    BUS_CAPACITY - df["simulated_occupancy_before"]
)

df["simulated_passengers_boarded"] = np.minimum(
    df["simulated_passenger_demand"],
    df["simulated_available_capacity"]
)

df["simulated_occupancy_after"] = (
    df["simulated_occupancy_before"]
    + df["simulated_passengers_boarded"]
)

# Estimated chance that a waiting passenger can board
df["simulated_boarding_probability"] = (
    df["simulated_passengers_boarded"]
    / df["simulated_passenger_demand"]
)

# --------------------------------------------------
# 7. CLASSIFY CROWD LEVEL
# --------------------------------------------------

def classify_crowd(occupancy):

    load_factor = occupancy / BUS_CAPACITY

    if load_factor < 0.40:
        return "Low"

    elif load_factor < 0.70:
        return "Medium"

    elif load_factor < 0.90:
        return "High"

    else:
        return "Very High"


df["simulated_crowd_level"] = (
    df["simulated_occupancy_after"].apply(classify_crowd)
)

# --------------------------------------------------
# 8. SAVE THE SIMULATED DATASET
# --------------------------------------------------

output_path = "data/processed/synthetic_crowd_data.csv"

df.to_csv(output_path, index=False)

# --------------------------------------------------
# 9. DISPLAY RESULTS
# --------------------------------------------------

print("\n" + "=" * 65)
print("CROWDWISE - SYNTHETIC CROWD DATA")
print("=" * 65)

print("\nTotal simulated bus trips:", len(df))

print("\nCrowd level distribution:")
print(df["simulated_crowd_level"].value_counts())

print("\nAverage occupancy before boarding:")
print(round(df["simulated_occupancy_before"].mean(), 2))

print("\nAverage occupancy after boarding:")
print(round(df["simulated_occupancy_after"].mean(), 2))

print("\nAverage passenger demand:")
print(round(df["simulated_passenger_demand"].mean(), 2))

print("\nAverage boarding probability:")
print(round(df["simulated_boarding_probability"].mean(), 3))

print("\nSample records:")
print(
    df[
        [
            "route_short_name",
            "departure_time",
            "time_period",
            "simulated_occupancy_before",
            "simulated_passenger_demand",
            "simulated_occupancy_after",
            "simulated_boarding_probability",
            "simulated_crowd_level"
        ]
    ].head(15).to_string(index=False)
)

print("\nSaved dataset to:", output_path)

print("\n" + "=" * 65)
print("SYNTHETIC CROWD DATA GENERATION COMPLETED!")
print("=" * 65)
