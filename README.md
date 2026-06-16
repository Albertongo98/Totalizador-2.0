# Totalizador 2.0

Aplicación Windows (Tkinter) para consolidar ventas por departamento desde correos (.eml), exportar a Excel y generar gráficos.

## Estructura
- `src/main.py`: UI Tkinter.
- `src/core.py`: lógica de extracción, Excel y gráficos.
- `requirements.txt`: dependencias.
- `compile.bat`: compila con PyInstaller (genera `dist/Totalizador 2.0.exe`).

## Ejecutar en desarrollo
```powershell
# En PowerShell, desde la carpeta del proyecto
python -m src.main
```

## Compilar (portable)
```powershell
# Ejecuta el .bat, crea venv, instala deps y genera el .exe
./compile.bat
```
El ejecutable queda en `dist/Totalizador 2.0.exe`. Copia también cualquier archivo `.xlsx` que necesites compartir (no es obligatorio para correr).

## Notas
- La extracción corrige formatos del correo (quoted-printable) y normaliza nombres de depto:
  - Tas./Tasa . → Tasa 0%
  - Tortillas → Tortillas de Maíz
  - Tortillas De → Tortillas de Harina
- Requiere Windows para el binario.
