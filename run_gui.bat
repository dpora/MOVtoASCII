@echo off
echo ASCII Art Converter
echo ==================
echo.
echo Usage:
echo   run_gui.bat                    - Start GUI interface
echo   run_gui.bat [image/video file] - Convert file with GUI
echo   run_gui.bat --help             - Show command line help
echo.

REM Check if conda is available
where conda >nul 2>&1
if %errorlevel% neq 0 (
    echo Warning: Conda not found in PATH. Trying to use system Python...
    if "%1"=="" (
        python ascii_interface.py
    ) else (
        python ascii_interface.py %*
    )
) else (
    if "%1"=="" (
        conda run -p C:\Users\136dp\anaconda3 --no-capture-output python ascii_interface.py
    ) else (
        conda run -p C:\Users\136dp\anaconda3 --no-capture-output python ascii_interface.py %*
    )
)

if %errorlevel% neq 0 (
    echo.
    echo Error running the program. Make sure you have the required packages installed:
    echo   pip install pillow numpy opencv-python
    echo.
    pause
)