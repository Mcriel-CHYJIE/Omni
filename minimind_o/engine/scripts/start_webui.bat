@echo off
chcp 65001 >nul
cd /d D:\Projects\09_minimind-o\webui

echo ========================================
echo  启动 MiniMind-O WebUI
echo ========================================
echo.
echo 正在加载模型 (首次启动约 30~60 秒)...
echo.
echo WebUI 地址: http://127.0.0.1:7860
echo ========================================
echo.

D:\Anaconda3\envs\Pytorch\python.exe web_demo.py --load_from ../ --port 7860

pause
