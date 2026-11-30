@echo off
echo =======================================================
echo   AI-Based Coastal Risk Mapping - Streamlit Launcher
echo =======================================================
if not exist venv (
    echo Creating Python virtual environment...
    python -m venv venv
)
call venv\Scripts\activate
echo Installing dependencies...
pip install -r requirements.txt
echo Verifying ML model...
python ml\train_model.py
echo Launching Streamlit app in your browser...
streamlit run app.py
pause
