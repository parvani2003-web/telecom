@echo off
echo ================================================
echo Telecom Service Assistant
echo ================================================
echo.

REM Check if .env file exists
if not exist .env (
    echo WARNING: .env file not found!
    echo Please create a .env file with your OPENAI_API_KEY
    echo.
    echo Example:
    echo OPENAI_API_KEY=sk-your-key-here
    echo.
    pause
    exit /b 1
)

REM Check if virtual environment exists
if not exist venv (
    echo No virtual environment found.
    echo Creating virtual environment...
    python -m venv venv
    echo.
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install/update requirements
echo.
echo Installing/updating dependencies...
pip install -r requirements.txt --quiet

REM Run setup check
echo.
echo Running setup verification...
python setup.py
if errorlevel 1 (
    echo.
    echo Setup verification failed. Please fix the issues above.
    pause
    exit /b 1
)

REM Start the application
echo.
echo Starting Telecom Assistant...
echo.
streamlit run app.py

deactivate
