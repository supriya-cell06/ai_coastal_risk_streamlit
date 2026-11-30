# 🌊 AI-Based Coastal Risk Mapping (Streamlit Edition)

An end-to-end **AI/ML & GIS Web Application** built with **Streamlit**, **Scikit-learn (Random Forest)**, **Folium/Leaflet**, **Plotly**, **SQLite**, and **ReportLab**.

## 🚀 Quick Start (Windows / VS Code)

### Option 1: One-Click Run (Windows)
1. Extract the ZIP folder.
2. Double-click **`run_streamlit.bat`**.
3. Your browser will automatically open at `http://localhost:8501`.

### Option 2: Run in VS Code Terminal
```bash
cd ai_coastal_risk_streamlit
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python ml/train_model.py
streamlit run app.py
```

## ☁️ Deploy Free on Streamlit Community Cloud
1. Push this folder to a GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **New app**.
3. Select your repository, branch, and set **Main file path** to `app.py`.
4. Click **Deploy!**

## ⚠️ Disclaimer
This project uses realistic simulated data and AI predictions for college mini-project demonstration purposes only. It is not an official disaster warning system.
