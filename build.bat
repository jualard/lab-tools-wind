@echo off
title Compilar LabToolsWind v2.1.0
echo [1/3] Verificando dependencias...
python -m pip install --upgrade customtkinter pillow psutil pyinstaller

echo [2/3] Generando icono...
if exist make_icon.py (
    python make_icon.py
)

echo [3/3] Compilando LabToolsWind.exe...
if exist assets\suite.ico (
    python -m PyInstaller --noconfirm --clean --onefile --windowed --uac-admin --name "LabToolsWind" --icon "assets\suite.ico" --add-data "assets\suite.ico;assets" LabToolsWind.py
) else (
    python -m PyInstaller --noconfirm --clean --onefile --windowed --uac-admin --name "LabToolsWind" LabToolsWind.py
)

echo.
echo Listo! Tu ejecutable esta en: dist\LabToolsWind.exe
pause