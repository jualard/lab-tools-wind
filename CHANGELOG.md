# Changelog

Todos los cambios notables de **LabToolsWind** se documentan en este archivo.

## [2.1.1] - 2026-12-29

### Agregado
- Nuevo módulo **Drivers** en la barra lateral (`DriversView`):
  - Inventario de controladores firmados (`Win32_PnPSignedDriver`).
  - Detección de dispositivos con error PnP (`ConfigManagerErrorCode != 0`).
  - Listado de paquetes OEM con `pnputil /enum-drivers`.
  - Exportación de respaldo de drivers con `pnputil /export-driver * <carpeta>` (respetando modo **Dry-Run** y validación de Administrador).
- Helpers `get_oem_encoding()` y `_decode_cmd_bytes()` para decodificar correctamente salidas en español de comandos heredados de Windows.

### Corregido
- Codificación OEM (`GetOEMCP()` / respaldo `cp850`) aplicada en `ping`, `ipconfig` e `ipconfig /flushdns` para eliminar caracteres corruptos (``) en el registro.
- Mantiene decodificación UTF-8 en `winget` y PowerShell.

### Mejorado
- Salidas de **Soporte TI** y **Drivers** mejor organizadas con separadores `log_section()`.
- Avisador de actualizaciones de GitHub con descarga directa del `.exe` hacia la carpeta `Descargas`.

## [2.1.0]

### Destacado
- Consolidación de módulos en arquitectura modular de un solo archivo (`customtkinter`, tema oscuro estilo Windows 11, ES/EN y modo simulación **Dry-Run**).
- Integración de **Inicio**, **AppVault**, **DiskRescue**, **NetBackup**, **Organizador**, **Soporte TI**, **WinOptimizer** e **Integridad OS**.