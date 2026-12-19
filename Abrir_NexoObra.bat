@echo off
setlocal
pushd "%~dp0"
set PYTHONUTF8=1
if not exist "requirements.txt" goto :extraer
if not exist "demo.py" goto :extraer
if not exist "agentes\lanzar.py" goto :extraer
title NexoObra - Demostracion local
if exist ".venv\Scripts\python.exe" goto :revisar
echo Preparando entorno local de NexoObra...
py -3 -c "import sys; assert sys.version_info >= (3,10)" >nul 2>&1
if not errorlevel 1 (
    py -3 -m venv .venv
    if errorlevel 1 goto :error
    goto :revisar
)
python -c "import sys; assert sys.version_info >= (3,10)" >nul 2>&1
if errorlevel 1 goto :sinpython
python -m venv .venv
if errorlevel 1 goto :error

:revisar
".venv\Scripts\python.exe" -c "from PyQt6.QtWidgets import QApplication; from PyQt6.QtSvg import QSvgRenderer" >nul 2>&1
if not errorlevel 1 goto :abrir
echo Instalando PyQt6 por primera vez. Necesitas conexion a Internet.
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto :error

:abrir
echo Abriendo NexoObra. Mantener esta consola abierta mientras usas la app.
".venv\Scripts\python.exe" demo.py
if errorlevel 1 goto :error
popd
exit /b 0

:sinpython
echo Instala Python 3.10 o superior desde python.org y vuelve a abrir este archivo.
echo En la instalacion de Python selecciona Add Python to PATH.
pause
popd
exit /b 1

:error
echo No fue posible iniciar NexoObra. Revisa el error mostrado arriba.
pause
popd
exit /b 1

:extraer
echo Extrae TODOS los archivos del ZIP antes de ejecutar Abrir_NexoObra.bat.
pause
popd
exit /b 1
