import streamlit as st
from database.db import (
    init_db, get_all_locations, add_location, delete_location, get_prediction_history
)
from ml.prediction import predict_coastal_risk, load_model
from ml.train_model import train_and_save_model

st.set_page_config(page_title="Admin Panel - Coastal Risk AI", page_icon="⚙️", layout="wide")

init_db()
load_model()

# Simple Admin Login Gate (Default: admin / admin123)
if "admin_logged_in" not in st.session_state:
    st.session_state["admin_logged_in"] = False

if not st.session_state["admin_logged_in"]:
    st.title("🔐 Admin Panel Login")
    st.caption("Authorized access only — Coastal Risk Mapping Database & ML Management")

    with st.form("admin_login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submit = st.form_submit_button("Login")

    if submit:
        if username == "admin" and password == "admin123":
            st.session_state["admin_logged_in"] = True
            st.rerun()
        else:
            st.error("Invalid username or password.")
    st.stop()

# Logout button in sidebar
with st.sidebar:
    st.success("Logged in as **Admin**")
    if st.button("🚪 Logout"):
        st.session_state["admin_logged_in"] = False
        st.rerun()

st.title("⚙️ Admin Panel — Data & Model Management")
df_locs = get_all_locations()

tab1, tab2, tab3 = st.tabs(["➕ Add Location", "🗂️ Manage Records", "📜 Prediction History & ML"])

with tab1:
    with st.form("add_loc_form"):
        c1, c2 = st.columns(2)
        name = c1.text_input("Location Name")
        state = c2.selectbox("State", ["Karnataka", "Kerala", "Tamil Nadu", "Goa", "Maharashtra", "Andhra Pradesh"])
        c3, c4 = st.columns(2)
        lat = c3.number_input("Latitude", 6.0, 24.0, 12.91, 0.01)
        lon = c4.number_input("Longitude", 68.0, 88.0, 74.85, 0.01)

        c5, c6, c7 = st.columns(3)
        elev = c5.number_input("Elevation (m)", 0.1, 50.0, 5.0)
        dist = c6.number_input("Distance from Coast (km)", 0.1, 30.0, 1.2)
        rain = c7.number_input("Rainfall (mm/yr)", 200.0, 6000.0, 2800.0)

        c8, c9, c10, c11 = st.columns(4)
        slr = c8.number_input("Sea-Level Rise (mm/yr)", 0.5, 10.0, 3.5)
        ero = c9.number_input("Erosion Rate (m/yr)", 0.1, 10.0, 2.2)
        pop = c10.number_input("Population Density", 50.0, 25000.0, 3200.0)
        flood = c11.number_input("Flood Freq (/decade)", 0, 25, 6)

        if st.form_submit_button("Save & Classify Location"):
            if not name.strip():
                st.error("Please enter a location name.")
            else:
                params = {
                    "coastal_elevation": elev, "distance_from_coastline": dist,
                    "rainfall_intensity": rain, "sea_level_rise": slr,
                    "coastal_erosion_rate": ero, "population_density": pop,
                    "historical_flood_frequency": flood,
                }
                pred = predict_coastal_risk(params)
                add_location({
                    "name": name.strip(), "state": state, "latitude": lat, "longitude": lon,
                    **params, "risk_level": pred["risk_level"], "risk_probability": pred["risk_probability"],
                })
                st.success(f"Added {name} ({pred['risk_level']}, {pred['risk_probability']}%)!")
                st.rerun()

with tab2:
    st.dataframe(df_locs, use_container_width=True)
    del_id = st.number_input("Enter Location ID to Delete", min_value=1, step=1)
    if st.button("🗑️ Delete Location Record"):
        delete_location(int(del_id))
        st.warning(f"Deleted location ID {del_id}.")
        st.rerun()

with tab3:
    if st.button("🔄 Retrain Random Forest Model"):
        payload = train_and_save_model(force_regenerate=True)
        load_model(force_reload=True)
        st.success(f"Model retrained successfully! New Test Accuracy: {payload['accuracy']}%")
    st.subheader("Prediction History Log")
    st.dataframe(get_prediction_history(50), use_container_width=True)
