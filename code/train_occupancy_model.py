
import pandas as pd
import numpy as np
import joblib

from xgboost import XGBRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error, r2_score

print("=" * 65)
print("CROWDWISE - BUS OCCUPANCY PREDICTION MODEL")
print("=" * 65)

# --------------------------------------------------
# 1. LOAD DATASET
# --------------------------------------------------

data_path = "data/processed/synthetic_crowd_data.csv"

df = pd.read_csv(data_path)

print("\nDataset loaded successfully!")
print("Total records:", len(df))

# --------------------------------------------------
# 2. SELECT INPUT FEATURES
# --------------------------------------------------

features = [
    "route_short_name",
    "departure_minutes",
    "time_period",
    "simulated_occupancy_before",
    "simulated_passenger_demand"
]

target = "simulated_occupancy_after"

X = df[features].copy()
y = df[target].copy()

# --------------------------------------------------
# 3. CONVERT CATEGORICAL DATA INTO NUMBERS
# --------------------------------------------------

X["route_short_name"] = X["route_short_name"].astype(str)

X = pd.get_dummies(
    X,
    columns=["route_short_name", "time_period"],
    dtype=int
)

print("\nInput features after encoding:")
print(X.columns.tolist())

# --------------------------------------------------
# 4. SPLIT DATA INTO TRAINING AND TESTING SETS
# --------------------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42
)

print("\nTraining records:", len(X_train))
print("Testing records:", len(X_test))

# --------------------------------------------------
# 5. CREATE XGBOOST REGRESSION MODEL
# --------------------------------------------------

model = XGBRegressor(
    n_estimators=200,
    max_depth=4,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    objective="reg:squarederror",
    random_state=42
)

# --------------------------------------------------
# 6. TRAIN THE MODEL
# --------------------------------------------------

print("\nTraining XGBoost model...")

model.fit(X_train, y_train)

print("Model training completed!")

# --------------------------------------------------
# 7. PREDICT OCCUPANCY
# --------------------------------------------------

y_pred = model.predict(X_test)

# Keep predictions within the assumed bus capacity
y_pred = np.clip(y_pred, 0, 50)

# --------------------------------------------------
# 8. EVALUATE MODEL PERFORMANCE
# --------------------------------------------------

mae = mean_absolute_error(y_test, y_pred)

rmse = np.sqrt(
    mean_squared_error(y_test, y_pred)
)

r2 = r2_score(y_test, y_pred)

print("\n" + "=" * 65)
print("MODEL EVALUATION RESULTS")
print("=" * 65)

print(f"\nMean Absolute Error (MAE): {mae:.3f}")
print(f"Root Mean Squared Error (RMSE): {rmse:.3f}")
print(f"R2 Score: {r2:.3f}")

# --------------------------------------------------
# 9. DISPLAY SAMPLE PREDICTIONS
# --------------------------------------------------

results = pd.DataFrame({
    "Actual Occupancy": y_test.values,
    "Predicted Occupancy": np.round(y_pred, 2)
})

results["Absolute Error"] = abs(
    results["Actual Occupancy"]
    - results["Predicted Occupancy"]
)

print("\nSample predictions:")
print(results.head(15).to_string(index=False))

# --------------------------------------------------
# 10. FEATURE IMPORTANCE
# --------------------------------------------------

importance = pd.DataFrame({
    "Feature": X.columns,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    by="Importance",
    ascending=False
)

print("\nFeature importance:")
print(importance.to_string(index=False))

# --------------------------------------------------
# 11. SAVE MODEL AND FEATURE INFORMATION
# --------------------------------------------------

model_path = "data/processed/occupancy_model.pkl"

joblib.dump(
    {
        "model": model,
        "feature_columns": X.columns.tolist()
    },
    model_path
)

# Save test predictions
results_path = "data/processed/occupancy_predictions.csv"

results.to_csv(results_path, index=False)

# Save evaluation metrics
metrics_path = "data/processed/occupancy_model_metrics.txt"

with open(metrics_path, "w") as file:
    file.write("CrowdWise Occupancy Prediction Model\n")
    file.write(f"MAE: {mae:.4f}\n")
    file.write(f"RMSE: {rmse:.4f}\n")
    file.write(f"R2 Score: {r2:.4f}\n")

print("\nSaved model:", model_path)
print("Saved predictions:", results_path)
print("Saved metrics:", metrics_path)

print("\n" + "=" * 65)
print("OCCUPANCY MODEL TRAINING COMPLETED!")
print("=" * 65)
