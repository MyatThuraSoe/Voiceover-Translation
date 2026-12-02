@echo off
cd /d "%~dp0"

REM Developer license secret (must match app/license_core.py).
REM ROTATE THIS BEFORE PRODUCTION SHIPPING.
set "RECAP_LICENSE_SECRET=recap-upgrade-v2-license-secret-rotate-me"

echo ==========================================
echo   RecapUpgrade License Key Generator
echo ==========================================
echo.

REM Check if Java is installed
where java >nul 2>&1
if errorlevel 1 (
    echo ERROR: Java is not installed or not in PATH.
    echo.
    echo Please install JDK from: https://www.oracle.com/java/technologies/downloads/
    echo Or download OpenJDK from: https://adoptium.net/
    echo.
    pause
    exit /b 1
)

echo Java found. Compiling KeyGenerator...
javac KeyGenerator.java 2>&1
if errorlevel 1 (
    echo.
    echo ERROR: Compilation failed. Check the errors above.
    echo.
    pause
    exit /b 1
)

echo.
echo Compilation successful. Launching KeyGenerator...
echo.

java -cp . KeyGenerator
if errorlevel 1 (
    echo.
    echo ERROR: Failed to run KeyGenerator.
    echo.
    pause
    exit /b 1
)

echo.
echo KeyGenerator closed.
pause
