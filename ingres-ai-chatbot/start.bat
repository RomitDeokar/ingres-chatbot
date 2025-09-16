@echo off
echo ===============================================
echo      INGRES AI ChatBot - Quick Start
echo ===============================================
echo.

echo Checking Python installation...
python --version
if %errorlevel% neq 0 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8+ from https://python.org
    pause
    exit /b 1
)

echo.
echo Installing dependencies...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo Setting up the project...
python setup.py

echo.
echo Starting Ollama service (if installed)...
start "" ollama serve

echo.
echo Pulling Llama 3.2 1B model (if not already downloaded)...
ollama pull llama3.2:1b

echo.
echo Waiting for Ollama to start...
timeout /t 5 /nobreak > nul

echo.
echo Starting INGRES AI ChatBot...
streamlit run app.py

pause
