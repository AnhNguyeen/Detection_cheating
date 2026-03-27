@echo off
:: 1. Ép Windows nhận đúng thư mục chứa file .bat này làm thư mục gốc
cd /d "%~dp0"

title KHOI DONG HE THONG AI - DANG CHAY...
color 0a

echo ======================================================
echo    HE THONG GIAM SAT GIAN LAN - KHOI DONG
echo ======================================================
echo.


if not exist "Backend\" (
    pause
    exit
)

echo [1/2] Dang khoi dong Backend FastAPI...
:: Mở cửa sổ mới, di chuyển vào Backend và chạy uvicorn. Lệnh /k 
start "AI Backend Server" cmd /k "cd Backend && uvicorn api:app --reload"

echo.
echo [2/2] Dang cho AI khoi dong (5 giay)...
timeout /t 5 /nobreak > nul

:: 3. Kiểm tra xem file index.html có tồn tại không
if not exist "index.html" (
    pause
    exit
)

echo.
echo Dang mo giao dien Web...
start index.html

echo.
pause