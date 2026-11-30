import os
import pickle
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASET_PATH = os.path.join(BASE_DIR, "dataset.csv")
MODEL_PATH = os.path.join(BASE_DIR, "saved_model.pkl")

FEATURE_COLUMNS = [
    "coastal_elevation",
    "distance_from_coastline",
    "rainfall_intensity",
    "sea_level_rise",
    "coastal_erosion_rate",
    "population_density",
    "historical_flood_frequency",
]


def generate_synthetic_dataset(n_samples=600, random_state=42):
    """Generate realistic simulated Indian coastal risk dataset for demonstration."""
    rng = np.random.default_rng(random_state)

    coastal_elevation = np.round(rng.uniform(0.5, 25.0, n_samples), 2)
    distance_from_coastline = np.round(rng.uniform(0.1, 15.0, n_samples), 2)
    rainfall_intensity = np.round(rng.uniform(600, 4200, n_samples), 1)
    sea_level_rise = np.round(rng.uniform(1.0, 6.5, n_samples), 2)
    coastal_erosion_rate = np.round(rng.uniform(0.1, 5.5, n_samples), 2)
    population_density = np.round(rng.uniform(150, 12000, n_samples), 0)
    historical_flood_frequency = rng.integers(0, 16, n_samples)

    score = (
        (25.0 - coastal_elevation) * 2.2
        + (15.0 - distance_from_coastline) * 1.9
        + (rainfall_intensity / 4200.0) * 18.0
        + (sea_level_rise / 6.5) * 16.0
        + (coastal_erosion_rate / 5.5) * 18.0
        + (population_density / 12000.0) * 12.0
        + (historical_flood_frequency / 15.0) * 20.0
        + rng.normal(0, 2.5, n_samples)
    )

    q1, q2 = np.percentile(score, [33, 67])
    risk_level = [
        "High Risk" if s >= q2 else ("Medium Risk" if s >= q1 else "Low Risk")
        for s in score
    ]

    df = pd.DataFrame({
        "coastal_elevation": coastal_elevation,
        "distance_from_coastline": distance_from_coastline,
        "rainfall_intensity": rainfall_intensity,
        "sea_level_rise": sea_level_rise,
        "coastal_erosion_rate": coastal_erosion_rate,
        "population_density": population_density,
        "historical_flood_frequency": historical_flood_frequency,
        "risk_level": risk_level,
    })
    df.to_csv(DATASET_PATH, index=False)
    return df


def train_and_save_model(force_regenerate=False):
    if force_regenerate or not os.path.exists(DATASET_PATH):
        df = generate_synthetic_dataset()
    else:
        df = pd.read_csv(DATASET_PATH)

    X = df[FEATURE_COLUMNS]
    y = df["risk_level"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    model = RandomForestClassifier(
        n_estimators=180,
        max_depth=14,
        min_samples_split=3,
        random_state=42,
    )
    model.fit(X_train, y_train)
    acc = accuracy_score(y_test, model.predict(X_test))

    payload = {
        "model": model,
        "features": FEATURE_COLUMNS,
        "accuracy": round(acc * 100, 2),
        "classes": list(model.classes_),
    }
    with open(MODEL_PATH, "wb") as f:
        pickle.dump(payload, f)
    print(f"Model trained and saved to {MODEL_PATH} (Accuracy: {payload['accuracy']}%)")
    return payload


if __name__ == "__main__":
    train_and_save_model()
