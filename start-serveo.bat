@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo [1/2] 启动网页服务（本地 8501）...
start "career-rag-web" cmd /c "python -m streamlit run app.py --server.port 8501 --server.address 0.0.0.0 --browser.gatherUsageStats false"

timeout /t 8 >nul

echo [2/2] 启动公网隧道（Serveo，Cloudflare 被限流时的备用方案）...
echo.
echo   下方出现的 https://xxx.serveousercontent.com 就是公网地址
echo   访问者第一次打开会看到 Serveo 提示页，点「Continue to Site」即可
echo.
ssh -o StrictHostKeyChecking=no -o ServerAliveInterval=30 -R 80:localhost:8501 serveo.net
