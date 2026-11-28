@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================
echo   集合可视化智能体 · 运行全部测试（测试文件目录）
echo ==========================================
where py >nul 2>nul
if %errorlevel%==0 (
    py 运行测试.py
) else (
    python 运行测试.py
)
echo.
pause
