@echo off
echo ========================================================
echo   Stardew Valley MasterMenu - Release Builder & Packager
echo ========================================================
echo.

echo [1/3] Running Verification Test Suite...
python test_engine.py
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Test suite failed! Aborting release build.
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [2/3] Building Standalone Executable with PyInstaller...
python build_exe.py
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] PyInstaller build failed!
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo [3/3] Packaging Release Archive...
powershell -Command "Compress-Archive -Path 'dist\StardewMasterMenu.exe', 'README.md', 'LICENSE' -DestinationPath 'dist\StardewMasterMenu_v1.0.0_Standalone.zip' -Force"

echo.
echo ========================================================
echo   BUILD & PACKAGING COMPLETE!
echo   Standalone EXE deployed to: Desktop\StardewMasterMenu.exe
echo   Release ZIP created at: dist\StardewMasterMenu_v1.0.0_Standalone.zip
echo ========================================================
pause
