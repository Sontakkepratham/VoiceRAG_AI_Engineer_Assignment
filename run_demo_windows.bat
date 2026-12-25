@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 (
  echo Python launcher not found. Install Python 3.11 x64 from python.org.
  pause
  exit /b 1
)
if not exist ".env" (
  echo Missing .env file. Copy .env.example to .env and add GROQ_API_KEY and TAVILY_API_KEY.
  pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Creating Python 3.11 virtual environment...
  py -3.11 -m venv .venv
  if errorlevel 1 (
    echo Python 3.11 was not found. Install it, then run this file again.
    pause
    exit /b 1
  )
)
echo Installing or updating frontend and backend dependencies...
".venv\Scripts\python.exe" -m pip install --upgrade pip
".venv\Scripts\python.exe" -m pip install -r requirements.txt -r requirements-api.txt
if errorlevel 1 (
  echo Dependency installation failed. Check Python version and internet connection.
  pause
  exit /b 1
)
start "VoiceRAG FastAPI backend" cmd /k "cd /d ""%~dp0"" && ""%~dp0.venv\Scripts\python.exe"" -m uvicorn app.main:app --host 127.0.0.1 --port 8000"
timeout /t 3 /nobreak >nul
start "VoiceRAG Streamlit frontend" cmd /k "cd /d ""%~dp0"" && set API_BASE_URL=http://127.0.0.1:8000 && ""%~dp0.venv\Scripts\python.exe"" -m streamlit run streamlit_app.py"
echo Streamlit: http://localhost:8501
echo API docs: http://localhost:8000/docs
echo Keep both terminal windows open.
pause
