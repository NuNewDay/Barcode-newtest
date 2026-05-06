@echo off
setlocal

REM Create venv
if not exist .venv (
  python -m venv .venv
)

call .venv\Scripts\activate

python -m pip install --upgrade pip
pip install -r requirements.txt
pip install pyinstaller

pyinstaller --clean --noconsole --onefile --name BarcodeStudio barcode_studio.py

echo.
echo Build complete!
echo EXE is in: dist\BarcodeStudio.exe
echo.
pause
