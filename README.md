# LabToolsWind v2.1.0

Utilidad todo-en-uno de mantenimiento, diagnóstico y soporte técnico para Windows 10/11.  
Autor: **jualar** · GitHub: https://github.com/jualard · Links: https://links.jualard.workers.dev/

## Módulos incluidos
1. **Inicio** — Diagnóstico rápido en 1 clic y exportación de reporte de sesión (`TXT` / `HTML`).
2. **AppVault** — Escaneo de aplicaciones con Winget, exportación e importación `.appvault`.
3. **DiskRescue** — Diagnóstico SMART, discos físicos, copia de rescate tolerante a errores y reparación ACL (con protección para `C:\`).
4. **NetBackup y Red** — Adaptadores IPv4/DNS/Gateway, exportación `.bat`, `flushdns`, cambio DNS, diagnóstico DNS/latencia, reinicio de `Spooler` y resets IP/Winsock.
5. **Organizador** — Clasificación por categoría o fecha, duplicados `SHA-256`, limpieza de carpetas vacías y Deshacer.
6. **Soporte TI** — Monitor CPU/RAM, inventario CSV, impresoras, ping, `winget upgrade`, tamaños de AppData/Descargas y salud OS/Defender/Firewall.
7. **WinOptimizer** — Listado de Appx protegidos, tareas programadas, servicios, limpieza de `%TEMP%`, Windows Update, caché de iconos, logs CBS/WER, auditoría de inicio, planes de energía y BCD.
8. **Integridad OS** — `DISM CheckHealth/RestoreHealth`, `SFC /scannow` y `CHKDSK C: /scan`.

## Compilación a `.exe`
Ejecuta `build.bat` (usa `--onefile --windowed --uac-admin` para abrir sin ventana de CMD y con permisos de administrador). El binario final se genera en `dist\LabToolsWind.exe`.