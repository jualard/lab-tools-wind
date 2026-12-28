# Changelog

## [2.1.0] - 2026-12-28
### Agregado
- **Integración unificada** en un solo archivo modular (`LabToolsWind.py`) con interfaz oscura estilo Windows 11 (`customtkinter`), soporte bilingüe **ES / EN** y **Modo Simulación (Dry-Run)** global.
- **Inicio (Dashboard):** Diagnóstico rápido en 1 clic (Host, CPU, RAM, Unidades, IP/DNS) y exportación de **Reporte TXT** y **Reporte HTML** de toda la sesión.
- **Integridad OS (nuevo módulo):** Ejecución con salida en tiempo real de `DISM /CheckHealth`, `DISM /RestoreHealth`, `SFC /scannow` y `CHKDSK C: /scan`.
- **NetBackup y Red:** Se añadieron **Diagnóstico DNS y latencia**, **Reiniciar cola de impresión (Spooler)**, **Reset IP Stack (`netsh int ip reset`)** y **Reset Winsock (`netsh winsock reset`)**.
- **Soporte TI e Inventario:** Se añadieron **Auditoría de tamaño de AppData y Descargas** y **Uptime real, OS, Defender y Firewall**.
- **WinOptimizer:** Se añadieron **Limpiar caché de Windows Update (`SoftwareDistribution`)**, **Reconstruir caché de iconos**, **Limpiar logs CBS / WER**, **Auditoría de inicio (Registro `Run` + carpetas Startup)**, **Listar planes de energía**, **Activar Alto Rendimiento** y **Lectura BCD**.
- **Cancelación en vivo:** El botón **Cancelar** ahora termina subprocesos activos en tiempo real.