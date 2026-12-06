@echo off
chcp 65001 >nul
echo Building ClusterVideoFixer.exe ...
echo.

pip show pyinstaller >nul 2>&1
if errorlevel 1 (
    echo Installing PyInstaller...
    pip install pyinstaller
)

echo.
echo This may take 1-2 minutes...
pyinstaller --onefile --noconsole --name ClusterVideoFixer --add-binary "ffmpeg.exe;." cluster_video_fixer.py

echo.
if exist "dist\ClusterVideoFixer.exe" (
    echo.
    echo BUILD SUCCESS!
    echo Check the dist folder for ClusterVideoFixer.exe
) else (
    echo.
    echo BUILD FAILED
)
pause
