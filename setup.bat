@echo off
REM Signature Verification System - Setup Script for Windows

echo.
echo ============================================================
echo   SIGNATURE VERIFICATION SYSTEM - SETUP (Windows)
echo ============================================================
echo.

REM Create virtual environment
echo Creating Python virtual environment...
python -m venv venv
if errorlevel 1 (
    echo Error: Could not create virtual environment
    exit /b 1
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
echo Upgrading pip...
python -m pip install --upgrade pip setuptools wheel

REM Install dependencies
echo Installing Python dependencies (this may take a few minutes)...
pip install -r requirements.txt
if errorlevel 1 (
    echo Warning: Some dependencies may have failed to install
)

REM Create directories
echo Creating data directories...
if not exist "data\raw" mkdir data\raw
if not exist "data\preprocessed" mkdir data\preprocessed
if not exist "data\csv" mkdir data\csv
if not exist "models" mkdir models
if not exist "results" mkdir results
if not exist "logs" mkdir logs

REM Create sample signer directories
echo Creating sample signer directories...
if not exist "data\raw\signer_001" mkdir data\raw\signer_001
if not exist "data\raw\signer_002" mkdir data\raw\signer_002
if not exist "data\raw\signer_003" mkdir data\raw\signer_003

echo.
echo ============================================================
echo SETUP COMPLETE!
echo ============================================================
echo.
echo Next Steps:
echo.
echo 1. Read the documentation:
echo    - QUICKSTART.md (5-minute guide)
echo    - README.md (full documentation)
echo.
echo 2. Add signature images:
echo    - Place images in data\raw\<signer_id>\
echo.
echo 3. Preprocess images:
echo    cd src
echo    python preprocess.py
echo.
echo 4. Train model:
echo    python train_siamese.py
echo.
echo 5. Start backend:
echo    python app.py
echo.
echo 6. (Optional) Start frontend:
echo    cd frontend
echo    npm install
echo    npm start
echo.
echo For detailed instructions, see INSTALLATION.md
echo.
echo ============================================================
echo.
pause
