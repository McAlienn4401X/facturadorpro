@echo off
setlocal
cd /d %~dp0

if not exist dist\CotizadorFacturadorPro.exe (
  echo No se encontro el archivo dist\CotizadorFacturadorPro.exe
  echo Ejecuta primero build_exe.bat
  pause
  exit /b 1
)

set "DESKTOP=%USERPROFILE%\Desktop"
copy /Y dist\CotizadorFacturadorPro.exe "%DESKTOP%\CotizadorFacturadorPro.exe" >nul

echo EXE copiado al escritorio:
echo %DESKTOP%\CotizadorFacturadorPro.exe
pause
