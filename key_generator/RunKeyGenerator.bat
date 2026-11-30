@echo off
cd /d "%~dp0"
echo Compiling KeyGenerator...
javac KeyGenerator.java
if errorlevel 1 (
    echo.
    echo ERROR: Compilation failed. Make sure JDK is installed and 'javac' is in PATH.
    pause
    exit /b 1
)
echo.
echo Launching KeyGenerator...
java -cp . KeyGenerator
