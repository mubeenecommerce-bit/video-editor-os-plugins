@echo off
setlocal EnableExtensions
title Video Editor Studio OS — Team 1-Click Setup & Two-Way Auto-Sync

echo ============================================================================
echo   VIDEO EDITOR OS v2.2 — 1-CLICK TEAM SETUP (ZERO GITHUB LOGIN TO PULL)
echo ============================================================================
echo.

if exist "D:\" (
    set "TARGET_ROOT=D:\Video_Editor_Studio"
) else (
    set "TARGET_ROOT=%USERPROFILE%\Video_Editor_Studio"
)
set "PLUGIN_DST=%USERPROFILE%\.gemini\config\plugins\video-editor-studio"
set "REPO_DIR=%~dp0"

if not exist "%TARGET_ROOT%" mkdir "%TARGET_ROOT%"
if not exist "%TARGET_ROOT%\scripts" mkdir "%TARGET_ROOT%\scripts"
if not exist "%TARGET_ROOT%\config" mkdir "%TARGET_ROOT%\config"
if not exist "%PLUGIN_DST%" mkdir "%PLUGIN_DST%"

echo [1/4] Installing Video Editor Studio plugin into %PLUGIN_DST% ...
if exist "%REPO_DIR%plugins\video-editor-studio" (
    xcopy /E /I /Y "%REPO_DIR%plugins\video-editor-studio" "%PLUGIN_DST%" >nul
)

echo [2/4] Installing Two-Way sync scripts into %TARGET_ROOT%\scripts ...
if exist "%REPO_DIR%scripts" (
    xcopy /E /I /Y "%REPO_DIR%scripts" "%TARGET_ROOT%\scripts" >nul
)

echo [3/4] Saving installed version metadata and Public GitHub sync config ...
if exist "%REPO_DIR%version.json" copy /Y "%REPO_DIR%version.json" "%TARGET_ROOT%\version.json" >nul
if not exist "%TARGET_ROOT%\config\sync_config.json" (
    > "%TARGET_ROOT%\config\sync_config.json" (
        echo {
        echo   "repo_name": "video-editor-os-plugins",
        "visibility": "public",
        echo   "repo_url": "https://github.com/mubeenecommerce-bit/video-editor-os-plugins",
        echo   "raw_version_url": "https://raw.githubusercontent.com/mubeenecommerce-bit/video-editor-os-plugins/main/version.json",
        echo   "repo_zip_url": "https://github.com/mubeenecommerce-bit/video-editor-os-plugins/archive/refs/heads/main.zip"
        echo }
    )
)

echo [4/4] Registering Windows Login Auto-Sync task (runs auto_sync.py --verify-and-pull)...
set "AUTO_CMD=python \"%TARGET_ROOT%\scripts\auto_sync.py\" --verify-and-pull"
schtasks /Create /TN "VideoEditorOSAutoSync" /TR "%AUTO_CMD%" /SC ONLOGON /F >nul 2>&1
if %ERRORLEVEL%==0 (
    echo   OK: Scheduled task 'VideoEditorOSAutoSync' created (runs at Windows logon).
) else (
    echo   NOTE: Could not register Scheduled Task (run as Admin if needed). Manual: python "%TARGET_ROOT%\scripts\auto_sync.py" --verify-and-pull
)

echo.
echo ============================================================================
echo   SETUP COMPLETE! Videos/Audio/Exports stay 100%% LOCAL on your PC.
echo   Manual Update Check: python "%TARGET_ROOT%\scripts\auto_sync.py" --verify-and-pull
echo   Two-Way Push (Collaborators): python "%TARGET_ROOT%\scripts\auto_sync.py" --push "v2.2.1" "Fix summary" --author "YourName"
echo ============================================================================
pause
