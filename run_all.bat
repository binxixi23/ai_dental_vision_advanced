@echo off
title AI Dental Vision Advanced - Clinical Control Suite
cls

echo =======================================================================
echo              KICH BAN TU DONG KHOI CHAY AI DENTAL NODE
echo =======================================================================
echo.

:: 1. Kiem tra va kich hoat moi truong ao venv
if exist venv\Scripts\activate.bat (
    echo [ INFO ] Dang kich hoat moi truong ao Python venv...
    call venv\Scripts\activate.bat
) else (
    echo [ ERROR ] Khong tim thay moi truong ao venv. 
    echo Hay dam bao venv nam dung thu muc goc cua du an.
    pause
    exit /b 1
)

echo.
echo =======================================================================
echo [ AUTO-CLEAN ] Dang quet va don dep file anh rac du thua trong Node...
echo =======================================================================
python clean_project.py

echo.
echo =======================================================================
echo [ STEP 1 ] KHOI CHAY PIPELINE HE THONG VA KHOI TAO DU LIEU LAM SANG
echo =======================================================================
python main.py

if %ERRORLEVEL% NEQ 0 (
    echo [ ERROR ] Co loi xay ra khi chay main.py. Vui long kiem tra lai!
    pause
    exit /b %ERRORLEVEL%
)

echo.
echo Bam mot phim bat ky de chuyen sang Giao dien dieu khien cua Nha si (CLI)...
pause > nul

echo.
echo =======================================================================
echo [ STEP 2 ] DANG MO BANG DIEU KHIEN CHUYEN DUNG DENTIST CLI
echo =======================================================================
python dentist_cli.py

pause
