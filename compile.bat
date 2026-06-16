@echo off
setlocal ENABLEDELAYEDEXPANSION
cd /d "%~dp0"

echo ==========================================
echo  Compilando Totalizador 2.0 (PyInstaller)
echo ==========================================
echo.

REM 0) Limpiar artefactos previos
echo [0/4] Limpiando artefactos previos...
if exist build (
    rmdir /s /q build
)
if exist dist (
    rmdir /s /q dist
)
for /d %%D in (src\__pycache__) do rmdir /s /q "%%D" 2>nul
echo Limpieza completada.

REM 1) Crear entorno virtual si no existe
if not exist .venv (
    echo [1/4] Creando entorno virtual .venv...
    py -3 -m venv .venv
    if %errorlevel% neq 0 (
        echo ERROR: No se pudo crear el entorno virtual.
        goto :end_error
    )
)

REM 2) Actualizar pip y deps
echo [2/4] Instalando dependencias...
call .\.venv\Scripts\python.exe -m pip install --upgrade pip
call .\.venv\Scripts\python.exe -m pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo ERROR: No se pudieron instalar las dependencias.
    goto :end_error
)

REM 3) Ejecutar PyInstaller (binario unico, sin consola)
echo [3/4] Empaquetando con PyInstaller...
call .\.venv\Scripts\python.exe -m PyInstaller "Totalizador 2.0.spec" --clean --noconfirm
if %errorlevel% neq 0 (
    echo ERROR: Fallo PyInstaller.
    goto :end_error
)

REM 4) Resultado
echo.
echo =====================================================
echo  COMPILACION EXITOSA
echo =====================================================
echo El archivo 'Totalizador 2.0.exe' esta en la carpeta 'dist'.
echo.
goto :end

:end_error
echo.
echo =====================================================
echo  ERROR DURANTE LA COMPILACION
echo =====================================================
echo Revisa los mensajes de error en la consola.
echo.

:end
pause
