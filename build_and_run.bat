@echo off
title Barcode Studio - กำลังติดตั้ง...
color 0A
echo ============================================
echo   Barcode Studio - Auto Build
echo ============================================
echo.

REM ตรวจว่ามี Python ไหม
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] ไม่พบ Python บนเครื่อง!
    echo กรุณาดาวน์โหลด Python จาก https://python.org
    echo แล้วติ๊ก "Add Python to PATH" ตอนติดตั้งด้วย
    pause
    exit /b 1
)

echo [1/4] สร้าง virtual environment...
if not exist .venv (
    python -m venv .venv
)

echo [2/4] เปิดใช้ venv...
call .venv\Scripts\activate

echo [3/4] ติดตั้ง library ที่จำเป็น...
python -m pip install --upgrade pip -q
pip install -r requirements.txt pyinstaller -q

echo [4/4] กำลัง build เป็น .exe ...
pyinstaller --clean --noconsole --onefile --name BarcodeStudio barcode_studio.py

echo.
echo ============================================
echo   สร้างเสร็จแล้ว!
echo   เปิดโปรแกรมได้ที่:  dist\BarcodeStudio.exe
echo ============================================
echo.

REM เปิดโฟลเดอร์ dist ให้เลย
explorer dist

pause
