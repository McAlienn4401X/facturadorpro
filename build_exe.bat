@echo off
setlocal
cd /d %~dp0

if not exist .venv (
  py -m venv .venv
)

call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt

pyinstaller --noconfirm --clean --windowed --onefile --name CotizadorFacturadorPro app.py

echo.
echo ==================================================
echo EXE generado en: dist\CotizadorFacturadorPro.exe
echo ==================================================
echo.
pause
