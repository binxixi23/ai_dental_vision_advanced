@echo off
title AI Dental Vision Advanced - Automated Unit Test Suite
cls

echo =======================================================================
echo         KICH BAN TU DONG CHAY LOI KIEM THU (UNIT TEST SUITE)
echo =======================================================================
echo.

:: 1. Kiem tra va kich hoat moi truong ao venv
if exist venv\Scripts\activate.bat (
    echo [ INFO ] Dang kich hoat moi truong ao Python venv...
    call venv\Scripts\activate.bat
) else (
    echo [ ERROR ] Khong tim thay moi truong ao venv cục bộ!
    pause
    exit /b 1
)

echo.
echo =======================================================================
echo [ EXECUTE ] Dang kich hoat kiem thu tu dong tren 4 module cot loi...
echo =======================================================================
echo.

:: Ép lệnh unittest discover quét chính xác vào thư mục con "test" của dự án
python -m unittest discover -s test -p "test_*.py"

echo.
echo =======================================================================
echo [ FINISHED ] Chu trinh kiem thu hoan tat. Kiem tra trang thai OK phia tren.
echo =======================================================================
pause
