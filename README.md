# LabToolsWind

Suite todo-en-uno de mantenimiento, diagnóstico y soporte técnico para Windows 10/11 en Python (`customtkinter`), con interfaz oscura estilo Windows 11, soporte bilingüe (ES/EN), modo simulación (**Dry-Run**) y compilación portable a `.exe` sin archivos JSON externos.

- **Versión actual:** `v2.1.1`
- **Autor:** JUALARD
- **GitHub:** https://github.com/jualard
- **Repositorio:** https://github.com/jualard/lab-tools-wind
- **Enlaces / Redes:** https://links.jualard.workers.dev/

## Módulos incluidos

1. **Inicio (`Dashboard`)**: Diagnóstico rápido en 1 clic (equipo, CPU, RAM, unidades, IP/DNS) y exportación de reportes unificados en TXT y HTML.
2. **AppVault**: Inventario de aplicaciones mediante `winget`, exportación de manifiesto `.appvault` y flujo de restauración.
3. **DiskRescue**: Consulta SMART y discos físicos, copia de rescate tolerante a errores, reparación de permisos ACL y protección de `C:\`.
4. **NetBackup**: Escaneo IPv4/DNS/Gateway, exportación de scripts `.bat`, `ipconfig /flushdns` (con decodificación OEM), aplicación de DNS, prueba de DNS/latencia, reinicio de Spooler y resets IP/Winsock.
5. **Organizador**: Clasificación por categoría o fecha (`Año-Mes`), detección de duplicados por SHA-256, limpieza de carpetas vacías y deshacer último movimiento.
6. **Soporte TI**: Monitor de CPU/RAM, exportación de inventario CSV, impresoras, `ping` (con decodificación OEM), `winget upgrade`, tamaño de `AppData`/Descargas y estado de OS, Defender y Firewall.
7. **WinOptimizer**: Listado de Appx (marcando protegidos), tareas programadas, servicios, auditoría de inicio, limpieza de `%TEMP%`/caché de Windows Update/iconos/logs CBS-WER, planes de energía y lectura BCD.
8. **Integridad OS**: `DISM /CheckHealth`, `DISM /RestoreHealth`, `sfc /scannow` y `chkdsk C: /scan`.
9. **Drivers**: Inventario de controladores firmados (`Win32_PnPSignedDriver`), detección de dispositivos con error PnP, listado de paquetes OEM (`pnputil /enum-drivers`) y respaldo con `pnputil /export-driver` (respetando Dry-Run y UAC).

## Novedades en v2.1.1

- Decodificación OEM (`GetOEMCP()` con respaldo a `cp850`) en comandos heredados como `ping` e `ipconfig` para evitar caracteres corruptos en consola.
- Nuevo módulo **Drivers** integrado en la barra lateral y en `NAV_ITEMS`.
- Avisador de actualizaciones de GitHub con descarga directa del `.exe` hacia `Descargas`.

## Uso y compilación

1. Ejecuta `LabToolsWind.py` con Python 3.12+ (recomendado con `customtkinter`, `Pillow` y `psutil`).
2. Para generar el ejecutable portable `dist\LabToolsWind.exe`, ejecuta `build.bat` (previa validación con `python -m py_compile LabToolsWind.py`).
3. Activa **Modo Simulación (Dry-Run)** en la barra superior antes de realizar cambios en red, permisos o sistema.

## Aviso

Varias acciones requieren privilegios de **Administrador** (UAC). Úsalo en entornos autorizados y valida siempre el modo Dry-Run antes de aplicar cambios en equipos de producción.