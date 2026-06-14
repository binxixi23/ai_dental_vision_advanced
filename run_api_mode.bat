@echo off
title AI Dental Vision - Server and Client Auto Launcher
cls

echo =======================================================================
echo          KICH BAN KICH HOAT SONG SONG CANG SERVER VA CLIENT
echo =======================================================================
echo.

:: 1. Kích hoạt cửa sổ thứ nhất chạy Máy chủ FastAPI Web Server
echo [ STEP 1 ] Dang khoi chay may chu Web Server FastAPI trong cua so moi...
start "AI Dental - Web Server API" cmd /k "call venv\Scripts\activate.bat && python main_server.py"

:: 2. Đợi 3 giây để đảm bảo cổng mạng uvicorn 8000 đã sẵn sàng lắng nghe
echo [ INFO ] Đang doi 3 giay de Server len cau hinh he thong...
timeout /t 3 /nobreak > nul

echo.
echo =======================================================================
echo [ STEP 2 ] Dang khoi chay Client gui anh thu nghiem len Server...
echo =======================================================================
call venv\Scripts\activate.bat
python test_api_client.py

echo.
echo [ FINISHED ] Luồng xử lý hoàn tất. Bạn có thể xem log truyền file ở cửa sổ Server.
pause
