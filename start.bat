@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo [1/2] 启动网页服务（本地 8501）...
start "career-rag-web" cmd /c "python -m streamlit run app.py --server.port 8501 --server.address 0.0.0.0 --browser.gatherUsageStats false"

timeout /t 8 >nul

echo [2/2] 启动公网隧道...
start "career-rag-tunnel" cmd /c "tools\cloudflared.exe tunnel --url http://localhost:8501 --no-autoupdate"

echo.
echo ============================================================
echo  本地地址: http://localhost:8501
echo  公网地址: 看「career-rag-tunnel」窗口里 https://xxx.trycloudflare.com
echo  （隧道重启后地址会变，重新复制即可）
echo ============================================================
echo.
pause
