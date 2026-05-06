@echo off
REM Database Setup Script

echo.
echo ====================================
echo Database Setup Utility
echo ====================================
echo.

if "%1"=="reset" (
    echo Resetting database...
    python setup_db.py reset
    goto end
)

if "%1"=="init" (
    echo Initializing database...
    python setup_db.py init
    goto end
)

if "%1"=="sample" (
    echo Creating sample data...
    python setup_db.py sample
    goto end
)

echo Usage: setup_db.bat [command]
echo.
echo Commands:
echo   reset   - Drop all tables and create fresh database with sample data
echo   init    - Initialize database tables only
echo   sample  - Create sample data only
echo.
echo Running default setup...
python setup_db.py

:end
pause
