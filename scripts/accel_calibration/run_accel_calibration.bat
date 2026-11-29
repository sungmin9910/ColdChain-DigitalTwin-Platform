@echo off
setlocal EnableDelayedExpansion
chcp 65001 > nul
set PYTHONIOENCODING=utf-8
title FDT Accel Calibration Launcher (MPU6050 400Hz)

cd /d "%~dp0..\.."

:MENU
cls
echo ============================================================
echo   FDT MPU6050 400Hz Accel Calibration Tool
echo   Workspace: %CD%
echo ============================================================
echo.
echo   [1] Step 1 : 6-Position Static Calibration (USB)
echo   [2] Step 2 : Extract Wireless Drop Data + QC (USB)
echo   [3] Step 3 : Generate Paper Plots ^& Report
echo   [4] Upload : Flash 400Hz Accel Firmware (beetle_c6_accel_cal)
echo   [0] Exit
echo.
set "CHOICE="
set /p "CHOICE=Select menu [0-4]: "
if defined CHOICE set "CHOICE=%CHOICE: =%"

if "%CHOICE%"=="1" goto STEP1
if "%CHOICE%"=="2" goto STEP2
if "%CHOICE%"=="3" goto STEP3
if "%CHOICE%"=="4" goto UPLOAD
if "%CHOICE%"=="0" goto END
goto MENU

:STEP1
echo.
echo [Step 1] 6-Position Static Calibration
set "COM_PORT="
set /p "COM_PORT=COM port (Enter for auto-detect, e.g. COM39): "
if "%COM_PORT%"=="" (
    python scripts\accel_calibration\step1_static_6pos_cal.py
) else (
    python scripts\accel_calibration\step1_static_6pos_cal.py --port %COM_PORT%
)
if errorlevel 1 (
    echo.
    echo [ERROR] Step 1 failed. Check USB port and firmware ^(beetle_c6_accel_cal^).
)
echo.
pause
goto MENU

:STEP2
echo.
echo [Step 2] Extract Wireless Drop Data + QC
set "DROP_H="
set /p "DROP_H=Drop height in cm (required, e.g. 5, 10, 15, 20, 25, 30): "
if "%DROP_H%"=="" (
    echo [WARN] Height is required. Returning to menu.
    pause
    goto MENU
)
set "COM_PORT="
set /p "COM_PORT=COM port (Enter for auto-detect, e.g. COM39): "
set "FF_ANS="
set /p "FF_ANS=Filter FREEFALL (>=40ms) only? [Y/n] (default Y): "
set "FF_FLAG=--only-freefall"
if /i "%FF_ANS%"=="n" set "FF_FLAG="

if "%COM_PORT%"=="" (
    python scripts\accel_calibration\step2_extract_drops.py --height %DROP_H% %FF_FLAG%
) else (
    python scripts\accel_calibration\step2_extract_drops.py --port %COM_PORT% --height %DROP_H% %FF_FLAG%
)
if errorlevel 1 (
    echo.
    echo [ERROR] Step 2 failed. Check USB port and drop records.
)
echo.
pause
goto MENU

:STEP3
echo.
echo [Step 3] Generate Paper Plots ^& Report
echo Available device directories in data\accel_calibration:
if exist "data\accel_calibration" (
    for /d %%D in ("data\accel_calibration\*") do echo   - %%~nxD
) else (
    echo   ^(none^)
)
echo.
set "DEV_ID="
set /p "DEV_ID=Device ID (default carrier-c6-04): "
if "%DEV_ID%"=="" set "DEV_ID=carrier-c6-04"
python scripts\accel_calibration\step3_generate_paper_plots.py --device-dir "data\accel_calibration\%DEV_ID%"
if errorlevel 1 (
    echo.
    echo [ERROR] Step 3 failed. Check data\accel_calibration\%DEV_ID%.
)
echo.
pause
goto MENU

:UPLOAD
echo.
echo [Upload] Flash beetle_c6_accel_cal firmware via PlatformIO
set "PIO_EXE=pio"
where pio >nul 2>&1
if errorlevel 1 (
    if exist "%USERPROFILE%\.platformio\penv\Scripts\pio.exe" (
        set "PIO_EXE=%USERPROFILE%\.platformio\penv\Scripts\pio.exe"
    ) else (
        echo [ERROR] PlatformIO ^(pio^) not found.
        pause
        goto MENU
    )
)
set "COM_PORT="
set /p "COM_PORT=COM port (Enter for auto-detect, e.g. COM39): "
pushd "Hardware_Prototypes\code26\test"
if "%COM_PORT%"=="" (
    "%PIO_EXE%" run -e beetle_c6_accel_cal -t upload
) else (
    "%PIO_EXE%" run -e beetle_c6_accel_cal -t upload --upload-port %COM_PORT%
)
popd
echo.
pause
goto MENU

:END
endlocal
exit /b 0
