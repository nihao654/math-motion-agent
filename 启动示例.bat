@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo ==========================================
echo   集合可视化智能体 · 运行 12 个集合示例
echo ==========================================
where py >nul 2>nul
if %errorlevel%==0 (
    py 智能体架构\运行智能体.py
) else (
    python 智能体架构\运行智能体.py
)
echo.
echo 运行结束。生成文件在 输出\ 目录。
pause
