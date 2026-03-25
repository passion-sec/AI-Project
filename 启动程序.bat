@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================
echo   Upload-Vuln-Tester v1.0
echo   正在启动...
echo ==========================================
python main.py
if errorlevel 1 (
    echo.
    echo [错误] 程序启动失败！
    echo 请检查：
    echo 1. 是否已安装 Python 3.10+
    echo 2. 是否已安装依赖: pip install -r requirements.txt
    echo.
    pause
)
