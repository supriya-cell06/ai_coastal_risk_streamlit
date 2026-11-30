import os
import pickle
import numpy as np
import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "saved_model.pkl")

FEATURE_LABELS = {
    "coastal_elevation": "Coastal Elevation (m)",
    "distance_from_coastline": "Distance from Coastline (km)",
    "rainfall_intensity": "Rainfall Intensity (mm/yr)",
    "sea_level_rise": "Sea-Level Rise (mm/yr)",
    "coastal_erosion_rate": "Coastal Erosion Rate (m/yr)",
    "population_density": "Population Density (/km²)",
    "historical_flood_frequency": "Historical Flood Frequency (/decade)",
}

_cached_payload = None


def load_model(force_reload=False):
    global _cached_payload
    if _cached_payload is not None and not force_reload:
        return _cached_payload
    if not os.path.exists(MODEL_PATH):
        from ml.train_model import train_and_save_model
        _cached_payload = train_and_save_model()
    else:
        with open(MODEL_PATH, "rb") as f:
            _cached_payload = pickle.load(f)
    return _cached_payload


def _analyze_factors(params):
    factors = []
    if params["coastal_elevation"] <= 5.0:
        factors.append(f"Very low coastal elevation ({params['coastal_elevation']} m) increases storm surge inundation exposure.")
    elif params["coastal_elevation"] <= 10.0:
        factors.append(f"Moderate coastal elevation ({params['coastal_elevation']} m) presents localized flooding vulnerability.")

    if params["distance_from_coastline"] <= 2.0:
        factors.append(f"Close proximity to shoreline ({params['distance_from_coastline']} km) amplifies direct wave and tidal impact.")

    if params["rainfall_intensity"] >= 2600:
        factors.append(f"Heavy annual rainfall ({params['rainfall_intensity']} mm/yr) elevates coastal drainage overflow risk.")

    if params["sea_level_rise"] >= 3.8:
        factors.append(f"Elevated sea-level rise trend ({params['sea_level_rise']} mm/yr) accelerates shoreline retreat.")

    if params["coastal_erosion_rate"] >= 2.5:
        factors.append(f"High coastal erosion rate ({params['coastal_erosion_rate']} m/yr) threatens shoreline stability.")

    if params["population_density"] >= 4500:
        factors.append(f"High population density ({int(params['population_density'])}/km²) increases socio-economic exposure.")

    if params["historical_flood_frequency"] >= 7:
        factors.append(f"Frequent historical flooding ({int(params['historical_flood_frequency'])} events/decade) indicates recurring vulnerability.")

    if not factors:
        factors.append("Environmental parameters remain within relatively stable thresholds with manageable coastal exposure.")
    return factors


def _build_recommendations(risk_level, params):
    recs = []
    if risk_level == "High Risk":
        recs.append("Prioritize coastal protection infrastructure such as seawalls, tetrapods, or mangrove bioshields.")
        recs.append("Enforce strict Coastal Regulation Zone (CRZ) setbacks and restrict new high-density construction.")
        recs.append("Upgrade early-warning telemetry, evacuation corridors, and stormwater pumping capacity.")
    elif risk_level == "Medium Risk":
        recs.append("Restore natural coastal buffers including mangroves, sand dunes, and wetland retention zones.")
        recs.append("Conduct periodic shoreline erosion monitoring using satellite remote sensing and GIS.")
        recs.append("Improve urban drainage systems and community flood preparedness drills.")
    else:
        recs.append("Maintain existing coastal vegetation belts and sustainable land-use zoning.")
        recs.append("Continue routine seasonal monitoring of sea-level and rainfall trends.")

    if params["coastal_erosion_rate"] >= 2.5:
        recs.append("Implement beach nourishment and geo-tube stabilization along eroding stretches.")
    if params["rainfall_intensity"] >= 2600:
        recs.append("Expand permeable surfaces and tidal floodgates to mitigate monsoon waterlogging.")
    return recs


def predict_coastal_risk(params):
    payload = load_model()
    model = payload["model"]
    features = payload["features"]

    row = pd.DataFrame([[float(params[col]) for col in features]], columns=features)
    prediction = model.predict(row)[0]
    proba = model.predict_proba(row)[0]
    classes = list(model.classes_)

    class_probs = {cls: round(float(p) * 100, 2) for cls, p in zip(classes, proba)}
    risk_probability = class_probs.get(prediction, round(float(np.max(proba)) * 100, 2))

    feature_importance = [
        {"feature": FEATURE_LABELS[f], "importance": round(float(imp) * 100, 2)}
        for f, imp in sorted(zip(features, model.feature_importances_), key=lambda x: x[1], reverse=True)
    ]

    factors = _analyze_factors(params)
    recommendations = _build_recommendations(prediction, params)

    explanation = (
        f"Simulated AI Assessment: Classified as {prediction} with {risk_probability}% model confidence. "
        f"Primary driver: {factors[0]}"
    )

    return {
        "risk_level": prediction,
        "risk_probability": risk_probability,
        "class_probabilities": class_probs,
        "explanation": explanation,
        "contributing_factors": factors,
        "recommendations": recommendations,
        "feature_importance": feature_importance,
        "model_accuracy": payload.get("accuracy", 85.0),
        "disclaimer": "Simulated AI prediction for academic/demonstration purposes only — not an official disaster warning.",
    }
