# -*- coding: utf-8 -*-
"""
LabToolsWind - All-in-One Windows Maintenance & IT Utility
Author: jualar
GitHub: https://github.com/jualard
Social: https://links.jualard.workers.dev/

Architecture: Single-file modular architecture (customtkinter, Windows 11 vivid dark theme)
Merged from JualardSuite-v2_2.py (full UI/shell + 7 modules) and wincore_lab.py (system integrity,
safe cache cleanup, startup/power audit, network/print tools, profile sizes, health & HTML report).

Modules:
  0. Inicio        (1-click quick diagnostics: Host, CPU, RAM, Drives, IP/DNS + HTML/TXT report export)
  1. AppVault      (Scan installed apps via Winget, backup .appvault manifest, restore)
  2. DiskRescue    (Physical/logical drive scan, SMART/health, fault-tolerant rescue copy, ACL repair, C:\\ guard)
  3. NetBackup     (Adapter IP/DNS/Gateway scan, export .bat script, flush DNS, apply DNS + DNS/ping, Spooler, IP/Winsock reset)
  4. Organizador   (Category/date sort, SHA-256 duplicate finder, empty folder cleanup, Undo, Dry-Run)
  5. Soporte TI    (CPU/RAM monitor, CSV inventory export, printers list, ping test, Winget upgrade check + AppData sizes, uptime/Defender/Firewall)
  6. WinOptimizer  (Protected Appx listing, scheduled tasks, running services, %TEMP%, SoftwareDistribution, icon cache, CBS/WER logs, Startup audit, Power plans, BCD)
  7. Integridad OS (DISM CheckHealth/RestoreHealth, SFC /scannow, CHKDSK C: /scan)
"""

from __future__ import annotations

import csv
import ctypes
import hashlib
import os
import platform
import shutil
import subprocess
import sys
import json
import threading
import tkinter as tk
import urllib.request
import webbrowser
from datetime import datetime, timedelta
from pathlib import Path
from tkinter import filedialog, messagebox
import customtkinter as ctk

try:
    import winreg
    HAS_WINREG = True
except Exception:
    HAS_WINREG = False

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except Exception:
    HAS_PIL = False

try:
    import psutil
    HAS_PSUTIL = True
except Exception:
    HAS_PSUTIL = False

# ==============================================================================
# GLOBAL CONFIG & THEME (Windows 11 Vivid Dark)
# ==============================================================================
APP_AUTHOR = "jualar"
APP_NAME = "LabToolsWind"
APP_VERSION = "2.1.1"
APP_USER_MODEL_ID = "jualar.LabToolsWind.AllInOne.2"
GITHUB_URL = "https://github.com/jualard"
SOCIAL_URL = "https://links.jualard.workers.dev/"
GITHUB_REPO = "jualard/lab-tools-wind"
RELEASES_API_URL = f"https://api.github.com/repos/{GITHUB_REPO}/releases/latest"

def _parse_version(v: str) -> tuple[int, ...]:
    cleaned = v.strip().lstrip("vV")
    parts = []
    for p in cleaned.split("."):
        digits = "".join(ch for ch in p if ch.isdigit())
        parts.append(int(digits) if digits else 0)
    return tuple(parts)

def check_github_update(current_version: str, timeout: int = 5) -> tuple[str, str, str, str] | None:
    """Retorna (nueva_version, html_url, exe_download_url, exe_name) si hay un Release más nuevo en GitHub."""
    req = urllib.request.Request(
        RELEASES_API_URL,
        headers={"User-Agent": f"LabToolsWind/{current_version}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        latest_tag = str(data.get("tag_name", "")).strip()
        html_url = str(data.get("html_url", f"https://github.com/{GITHUB_REPO}/releases/latest"))
        exe_url, exe_name = "", ""
        for asset in data.get("assets", []):
            name = str(asset.get("name", ""))
            if name.lower().endswith(".exe"):
                exe_url = str(asset.get("browser_download_url", ""))
                exe_name = name
                break
        if latest_tag and _parse_version(latest_tag) > _parse_version(current_version):
            return latest_tag, html_url, exe_url, exe_name
    except Exception:
        return None
    return None

THEME = {
    "bg_root": "#0b1120",
    "bg_sidebar": "#0f172a",
    "bg_card": "#1e293b",
    "bg_card_alt": "#162032",
    "bg_input": "#0f172a",
    "border": "#334155",
    "text_main": "#f8fafc",
    "text_muted": "#94a3b8",
    "accent": "#38bdf8",
    "accent_blue": "#2563eb",
    "success": "#22c55e",
    "warning": "#f59e0b",
    "danger": "#ef4444",
    "purple": "#a855f7",
    "teal": "#14b8a6",
}

MODULE_ACCENTS = {
    "dashboard": "#38bdf8",
    "appvault": "#38bdf8",
    "diskrescue": "#f59e0b",
    "netbackup": "#22c55e",
    "organizador": "#a855f7",
    "soporteti": "#14b8a6",
    "winoptimizer": "#3b82f6",
    "integridad": "#ef4444",
    "drivers": "#06b6d4",
}

PROTECTED_APPX_PREFIXES = (
    "Microsoft.WindowsStore",
    "Microsoft.DesktopAppInstaller",
    "Microsoft.WindowsTerminal",
    "Microsoft.WebView2",
    "Microsoft.VCLibs",
    "Microsoft.NET",
    "Microsoft.UI.Xaml",
    "Microsoft.Windows.ShellExperienceHost",
    "Microsoft.Windows.StartMenuExperienceHost",
    "Microsoft.Windows.SecHealthUI",
)

# ==============================================================================
# I18N (ES / EN)
# ==============================================================================
TRANSLATIONS: dict[str, dict[str, str]] = {
    "ES": {
        "shell.ready": "Listo.",
        "shell.admin_ok": "Admin: OK",
        "shell.admin_no": "Admin: NO",
        "shell.uac_btn": "Elevación UAC",
        "shell.uac_tip": "Reinicia LabToolsWind con privilegios de administrador.",
        "shell.dry_run": "Modo Simulación (Dry-Run)",
        "shell.dry_run_tip": "Cuando está activo, muestra lo que haría sin modificar archivos, red ni sistema.",
        "shell.help_btn": "Guía / Ayuda",
        "shell.help_title": "Guía rápida — LabToolsWind",
        "shell.help_body": (
            f"LabToolsWind v{APP_VERSION} — Autor: {APP_AUTHOR}\n"
            f"GitHub: {GITHUB_URL}\n"
            f"Social: {SOCIAL_URL}\n\n"
            "• Inicio: Diagnóstico rápido en 1 clic (equipo, CPU, RAM, unidades, IP) y reporte TXT/HTML de sesión.\n"
            "• AppVault: Escanea apps instaladas (Winget), exporta respaldo .appvault y carga para restaurar.\n"
            "• DiskRescue: SMART, lista de discos físicos, copia de rescate tolerante a errores y reparación ACL (C:\\ protegido).\n"
            "• NetBackup: Escanea adaptadores IPv4/DNS/Gateway, exporta .bat, flushdns, aplica DNS, prueba DNS/latencia, reinicia Spooler y reset IP/Winsock.\n"
            "• Organizador: Clasifica por categoría o fecha, detecta duplicados SHA-256, limpia vacías y Deshacer.\n"
            "• Soporte TI: Monitor CPU/RAM, inventario CSV, impresoras, ping 8.8.8.8, Winget, tamaño de AppData/Descargas y salud OS/Defender/Firewall.\n"
            "• WinOptimizer: Appx protegidos marcados, tareas programadas, servicios, limpieza de %TEMP%, caché Windows Update, iconos, logs CBS/WER, auditoría de inicio, planes de energía y lectura BCD.\n"
            "• Integridad OS: DISM CheckHealth/RestoreHealth, SFC /scannow y CHKDSK C: /scan.\n\n"
            "Consejo: Activa 'Modo Simulación (Dry-Run)' arriba a la derecha antes de ejecutar cambios delicados. Sin archivos JSON."
        ),
        "nav.dashboard": "Inicio",
        "nav.appvault": "AppVault",
        "nav.diskrescue": "DiskRescue",
        "nav.netbackup": "NetBackup",
        "nav.organizador": "Organizador",
        "nav.soporteti": "Soporte TI",
        "nav.winoptimizer": "WinOptimizer",
        "nav.integridad": "Integridad OS",
        "nav.drivers": "Drivers",
        "nav.dashboard_tip": "Resumen del equipo, diagnóstico rápido en 1 clic y reporte global",
        "nav.appvault_tip": "Inventario, respaldo .appvault y restauración de apps",
        "nav.diskrescue_tip": "Unidades, SMART, rescate de archivos y permisos ACL",
        "nav.netbackup_tip": "Adaptadores de red, .bat, DNS/latencia, Spooler y resets IP/Winsock",
        "nav.organizador_tip": "Clasificación, duplicados SHA-256, carpetas vacías y Undo",
        "nav.soporteti_tip": "Monitor CPU/RAM, CSV, impresoras, Winget, AppData y Defender/Firewall",
        "nav.winoptimizer_tip": "Appx protegidos, cachés, logs, inicio, planes de energía y BCD",
        "nav.integridad_tip": "DISM CheckHealth/RestoreHealth, SFC /scannow y CHKDSK C: /scan",
        "nav.drivers_tip": "Inventario de drivers, dispositivos con error y respaldo pnputil",
    },
    "EN": {
        "shell.ready": "Ready.",
        "shell.admin_ok": "Admin: OK",
        "shell.admin_no": "Admin: NO",
        "shell.uac_btn": "UAC Elevation",
        "shell.uac_tip": "Relaunch LabToolsWind with administrator privileges.",
        "shell.dry_run": "Simulation Mode (Dry-Run)",
        "shell.dry_run_tip": "When enabled, previews actions without modifying files, network, or system.",
        "shell.help_btn": "Guide / Help",
        "shell.help_title": "Quick Guide — LabToolsWind",
        "shell.help_body": (
            f"LabToolsWind v{APP_VERSION} — Author: {APP_AUTHOR}\n"
            f"GitHub: {GITHUB_URL}\n"
            f"Social: {SOCIAL_URL}\n\n"
            "• Dashboard: 1-click quick diagnostics (host, CPU, RAM, drives, IP) and TXT/HTML session report.\n"
            "• AppVault: Scans installed apps (Winget), exports .appvault backup, and loads for restore.\n"
            "• DiskRescue: SMART health, physical disk list, fault-tolerant rescue copy, and ACL repair (C:\\ protected).\n"
            "• NetBackup: Scans IPv4/DNS/Gateway adapters, exports .bat scripts, flushdns, DNS apply, DNS/latency test, Spooler restart, and IP/Winsock reset.\n"
            "• Organizer: Sorts by category or date, finds SHA-256 duplicates, cleans empty folders, and Undo.\n"
            "• TI Support: CPU/RAM monitor, CSV inventory, printers, ping 8.8.8.8, Winget, AppData/Downloads sizes, and OS/Defender/Firewall health.\n"
            "• WinOptimizer: Protected Appx list, scheduled tasks, services, %TEMP%, Windows Update cache, icon cache, CBS/WER logs, startup audit, power plans, and BCD read.\n"
            "• OS Integrity: DISM CheckHealth/RestoreHealth, SFC /scannow, and CHKDSK C: /scan.\n\n"
            "Tip: Turn on 'Simulation Mode (Dry-Run)' in the top-right corner before running sensitive changes. No JSON files."
        ),
        "nav.dashboard": "Dashboard",
        "nav.appvault": "AppVault",
        "nav.diskrescue": "DiskRescue",
        "nav.netbackup": "NetBackup",
        "nav.organizador": "Organizer",
        "nav.soporteti": "TI Support",
        "nav.winoptimizer": "WinOptimizer",
        "nav.integridad": "OS Integrity",
        "nav.drivers": "Drivers",
        "nav.dashboard_tip": "System overview, 1-click quick diagnostics and global report",
        "nav.appvault_tip": "Inventory, .appvault backup and app restore",
        "nav.diskrescue_tip": "Drives, SMART, file rescue copy and ACL permissions",
        "nav.netbackup_tip": "Network adapters, .bat, DNS/latency, Spooler and IP/Winsock resets",
        "nav.organizador_tip": "Sorting, SHA-256 duplicates, empty folders and Undo",
        "nav.soporteti_tip": "CPU/RAM monitor, CSV, printers, Winget, AppData and Defender/Firewall",
        "nav.winoptimizer_tip": "Protected Appx, caches, logs, startup, power plans and BCD",
        "nav.integridad_tip": "DISM CheckHealth/RestoreHealth, SFC /scannow and CHKDSK C: /scan",
        "nav.drivers_tip": "Driver inventory, device errors and pnputil backup",
    },
}


def t(key: str, lang: str = "ES") -> str:
    return TRANSLATIONS.get(lang.upper(), TRANSLATIONS["ES"]).get(key, key)


# ==============================================================================
# SYSTEM HELPERS (UAC, Silent Subprocess, Badge Icons)
# ==============================================================================
def set_app_user_model_id() -> None:
    if os.name == "nt":
        try:
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_USER_MODEL_ID)
        except Exception:
            pass


def is_admin() -> bool:
    if os.name != "nt":
        return True
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def relaunch_as_admin() -> bool:
    if os.name != "nt" or is_admin() or "--elevated" in sys.argv:
        return False
    args = [*sys.argv[1:], "--elevated"] if getattr(sys, "frozen", False) else [
        str(Path(sys.argv[0]).resolve()), *sys.argv[1:], "--elevated"
    ]
    params = subprocess.list2cmdline(args)
    rc = ctypes.windll.shell32.ShellExecuteW(None, "runas", sys.executable, params, None, 1)
    return rc > 32


def get_oem_encoding() -> str:
    if os.name == "nt":
        try:
            cp = int(ctypes.windll.kernel32.GetOEMCP())
            if cp > 0:
                return f"cp{cp}"
        except Exception:
            pass
    return "cp850"


def _decode_cmd_bytes(raw: bytes | None, preferred: str | None = None) -> str:
    if not raw:
        return ""
    candidates = []
    if preferred:
        candidates.append(preferred)
    else:
        candidates.extend(["utf-8", get_oem_encoding(), "cp1252"])
    for enc in candidates:
        try:
            text = raw.decode(enc)
            if "\ufffd" not in text:
                return text
        except Exception:
            continue
    return raw.decode(candidates[0], errors="replace")


def run_hidden(cmd: list[str], timeout: int = 120, encoding: str | None = None) -> subprocess.CompletedProcess:
    kwargs: dict = {"capture_output": True, "timeout": timeout}
    if os.name == "nt":
        kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        si = subprocess.STARTUPINFO()
        si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
        si.wShowWindow = subprocess.SW_HIDE
        kwargs["startupinfo"] = si
    cp = subprocess.run(cmd, **kwargs)
    stdout_txt = _decode_cmd_bytes(cp.stdout, encoding)
    stderr_txt = _decode_cmd_bytes(cp.stderr, encoding)
    return subprocess.CompletedProcess(cp.args, cp.returncode, stdout_txt, stderr_txt)


def run_powershell(script: str, timeout: int = 120) -> subprocess.CompletedProcess:
    return run_hidden(
        ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", script],
        timeout=timeout,
    )


def resource_path(rel: str) -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))
    return base / rel


def make_badge_icon(code: str, hex_color: str, size: int = 40) -> ctk.CTkImage | None:
    if not HAS_PIL:
        return None
    img = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    r, g, b = int(hex_color[1:3], 16), int(hex_color[3:5], 16), int(hex_color[5:7], 16)
    draw.rounded_rectangle((4, 4, size * 2 - 4, size * 2 - 4), radius=18, fill=(15, 23, 42), outline=(r, g, b), width=4)
    try:
        font = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", size=int(size * 0.78))
    except Exception:
        font = ImageFont.load_default()
    bbox = draw.textbbox((0, 0), code, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    draw.text(((size * 2 - tw) / 2 - bbox[0], (size * 2 - th) / 2 - bbox[1]), code, font=font, fill=(r, g, b))
    small = img.resize((size, size), Image.Resampling.LANCZOS)
    return ctk.CTkImage(light_image=small, dark_image=small, size=(size, size))


# ==============================================================================
# SAFE TOOLTIP & TASK RUNNER (with streaming subprocess support)
# ==============================================================================
class HoverTooltip:
    def __init__(self, widget, text_getter, delay_ms: int = 320):
        self.widget = widget
        self.text_getter = text_getter
        self.delay_ms = delay_ms
        self._after_id = None
        self._win = None

        for ev, cb in (("<Enter>", self._schedule), ("<Leave>", self._hide), ("<ButtonPress>", self._hide)):
            try:
                widget.bind(ev, cb, add="+")
            except (NotImplementedError, AttributeError):
                canvas = getattr(widget, "_canvas", None)
                if canvas is not None:
                    try:
                        canvas.bind(ev, cb, add="+")
                    except Exception:
                        pass

    def _schedule(self, _e=None):
        self._cancel()
        try:
            self._after_id = self.widget.after(self.delay_ms, self._show)
        except Exception:
            self._after_id = None

    def _cancel(self):
        if self._after_id:
            try:
                self.widget.after_cancel(self._after_id)
            except Exception:
                pass
            self._after_id = None

    def _show(self):
        if self._win is not None:
            return
        text = self.text_getter() if callable(self.text_getter) else str(self.text_getter)
        if not text:
            return
        try:
            x = self.widget.winfo_rootx() + 14
            y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
            tw = tk.Toplevel(self.widget)
            tw.wm_overrideredirect(True)
            tw.wm_geometry(f"+{x}+{y}")
            tw.configure(bg=THEME["border"])
            tk.Label(
                tw, text=text, justify="left", bg="#020617", fg=THEME["text_main"],
                font=("Segoe UI", 9), padx=9, pady=5, wraplength=340,
            ).pack(padx=1, pady=1)
            self._win = tw
        except Exception:
            self._win = None

    def _hide(self, _e=None):
        self._cancel()
        if self._win is not None:
            try:
                self._win.destroy()
            except Exception:
                pass
            self._win = None


class TaskRunner:
    def __init__(self, owner: ctk.CTk, progress_bar: ctk.CTkProgressBar, status_label: ctk.CTkLabel):
        self.owner = owner
        self.progress_bar = progress_bar
        self.status_label = status_label
        self.cancel_event = threading.Event()
        self.active_proc: subprocess.Popen | None = None

    def request_cancel(self):
        self.cancel_event.set()
        if self.active_proc and self.active_proc.poll() is None:
            try:
                self.active_proc.terminate()
            except Exception:
                pass

    def run(self, label: str, fn, on_done=None):
        self.cancel_event.clear()

        def _start():
            self.status_label.configure(text=label, text_color=THEME["accent"])
            self.progress_bar.configure(mode="indeterminate")
            self.progress_bar.start()

        self.owner.after(0, _start)

        def _worker():
            res, err = None, None
            try:
                res = fn(self.cancel_event)
            except Exception as exc:
                err = exc

            def _finish():
                self.progress_bar.stop()
                self.progress_bar.configure(mode="determinate")
                self.progress_bar.set(0)
                if err:
                    self.status_label.configure(text=f"Error: {err}", text_color=THEME["danger"])
                elif self.cancel_event.is_set():
                    self.status_label.configure(text="Cancelado.", text_color=THEME["warning"])
                else:
                    self.status_label.configure(text="OK", text_color=THEME["success"])
                if on_done:
                    on_done(res, err)

            self.owner.after(0, _finish)

        threading.Thread(target=_worker, daemon=True).start()

    def stream_cmd(self, label: str, cmd: list[str], log_fn, on_done=None):
        def _work(cancel_ev):
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) if os.name == "nt" else 0
            log_fn(f"[START] {label}: {' '.join(cmd)}")
            try:
                self.active_proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    creationflags=flags,
                )
                assert self.active_proc.stdout is not None
                for line in self.active_proc.stdout:
                    if cancel_ev.is_set():
                        self.active_proc.terminate()
                        break
                    cleaned = line.rstrip()
                    if cleaned:
                        log_fn(cleaned)
                rc = self.active_proc.wait()
                log_fn(f"[DONE] {label} (exit={rc})")
                return rc
            finally:
                self.active_proc = None

        self.run(label, _work, on_done)


# ==============================================================================
# BASE MODULE FRAME
# ==============================================================================
class BaseModuleView(ctk.CTkFrame):
    module_key = "dashboard"
    badge_code = "LT"
    title_es = "Módulo"
    title_en = "Module"
    desc_es = ""
    desc_en = ""

    def __init__(self, parent, app: "LabToolsWindApp"):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.accent = MODULE_ACCENTS.get(self.module_key, THEME["accent"])
        self._icon_img = make_badge_icon(self.badge_code, self.accent, size=40)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        header = ctk.CTkFrame(self, fg_color=THEME["bg_card"], corner_radius=12, border_width=1, border_color=THEME["border"])
        header.grid(row=0, column=0, sticky="ew", padx=4, pady=(2, 8))
        header.grid_columnconfigure(1, weight=1)

        if self._icon_img:
            ctk.CTkLabel(header, image=self._icon_img, text="").grid(row=0, column=0, rowspan=2, padx=(14, 10), pady=12)

        self.lbl_title = ctk.CTkLabel(header, text=self.title_es, font=ctk.CTkFont(size=20, weight="bold"), text_color=THEME["text_main"])
        self.lbl_title.grid(row=0, column=1, padx=2, pady=(12, 0), sticky="w")

        self.lbl_desc = ctk.CTkLabel(header, text=self.desc_es, font=ctk.CTkFont(size=12), text_color=THEME["text_muted"])
        self.lbl_desc.grid(row=1, column=1, padx=2, pady=(0, 12), sticky="w")

        self.controls = ctk.CTkFrame(self, fg_color=THEME["bg_card_alt"], corner_radius=12, border_width=1, border_color=THEME["border"])
        self.controls.grid(row=1, column=0, sticky="ew", padx=4, pady=(0, 8))

        log_card = ctk.CTkFrame(self, fg_color=THEME["bg_card"], corner_radius=12, border_width=1, border_color=THEME["border"])
        log_card.grid(row=2, column=0, sticky="nsew", padx=4, pady=(0, 4))
        log_card.grid_columnconfigure(0, weight=1)
        log_card.grid_rowconfigure(1, weight=1)

        bar = ctk.CTkFrame(log_card, fg_color="transparent")
        bar.grid(row=0, column=0, sticky="ew", padx=10, pady=(8, 4))

        self.lbl_log_title = ctk.CTkLabel(bar, text="Registro / Salida", font=ctk.CTkFont(size=12, weight="bold"), text_color=self.accent)
        self.lbl_log_title.pack(side="left")

        self.btn_clear = ctk.CTkButton(bar, text="Limpiar", width=78, height=26, fg_color="#334155", hover_color="#475569", command=self.clear_log)
        self.btn_clear.pack(side="right", padx=(6, 0))

        self.btn_export = ctk.CTkButton(bar, text="Exportar", width=86, height=26, fg_color="#1e40af", hover_color="#1d4ed8", command=self.export_log)
        self.btn_export.pack(side="right")

        self.txt_log = ctk.CTkTextbox(
            log_card, font=ctk.CTkFont(family="Consolas", size=12),
            fg_color="#090e1a", text_color="#e2e8f0", corner_radius=8,
        )
        self.txt_log.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))

        self.build_controls()

    def build_controls(self):
        pass

    def log(self, msg: str):
        stamp = datetime.now().strftime("%H:%M:%S")
        self.app.session_entries.append((stamp, self.module_key.upper(), msg))

        def _append():
            self.txt_log.insert("end", f"[{stamp}] {msg}\n")
            self.txt_log.see("end")

        self.after(0, _append)

    def log_section(self, title: str):
        line = "─" * 68
        self.log(line)
        self.log(f"■ {title}")
        self.log(line)

    def clear_log(self):
        self.txt_log.delete("1.0", "end")

    def export_log(self):
        content = self.txt_log.get("1.0", "end").strip()
        if not content:
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile=f"{self.module_key}_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if path:
            Path(path).write_text(content, encoding="utf-8")
            self.log(f"Registro exportado en: {path}")

    def confirm_action(self, detail: str) -> bool:
        if self.app.dry_run.get():
            self.log(f"[DRY-RUN] {detail}")
            return False
        title = "Confirmar acción del sistema" if self.app.lang == "ES" else "Confirm system action"
        msg = (f"Se ejecutará:\n\n{detail}\n\n¿Deseas continuar?"
               if self.app.lang == "ES" else f"About to run:\n\n{detail}\n\nContinue?")
        return messagebox.askyesno(title, msg)

    def set_language(self, lang: str):
        es = (lang == "ES")
        self.lbl_title.configure(text=self.title_es if es else self.title_en)
        self.lbl_desc.configure(text=self.desc_es if es else self.desc_en)
        self.lbl_log_title.configure(text="Registro / Salida" if es else "Log / Output")
        self.btn_clear.configure(text="Limpiar" if es else "Clear")
        self.btn_export.configure(text="Exportar" if es else "Export")


# ==============================================================================
# MODULE 0: DASHBOARD (+ HTML/TXT GLOBAL REPORT EXPORT)
# ==============================================================================
class DashboardView(BaseModuleView):
    module_key = "dashboard"
    badge_code = "LT"
    title_es = "Panel de Inicio"
    title_en = "Dashboard"
    desc_es = "Diagnóstico rápido del equipo en 1 clic: host, CPU, RAM, discos, IP y reporte unificado TXT/HTML."
    desc_en = "1-click quick system diagnostics: host, CPU, RAM, disks, IP and unified TXT/HTML report."

    def build_controls(self):
        row = ctk.CTkFrame(self.controls, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=12)

        ctk.CTkButton(row, text="Diagnóstico rápido (1 clic)", fg_color=THEME["accent_blue"], hover_color="#1d4ed8", command=self.run_diag).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="Ver Unidades", fg_color="#0f766e", hover_color="#0d9488", command=self.show_drives).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="IP Local / DNS", fg_color="#15803d", hover_color="#16a34a", command=self.show_ip).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="Reporte TXT", fg_color="#334155", hover_color="#475569", command=lambda: self.app.export_session_report("txt")).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="Reporte HTML", fg_color="#4338ca", hover_color="#3730a3", command=lambda: self.app.export_session_report("html")).pack(side="left")

        self.cards_frame = ctk.CTkFrame(self.controls, fg_color="transparent")
        self.cards_frame.pack(fill="x", padx=12, pady=(0, 12))
        self.stat_labels = {}
        for idx, (k, lbl, col) in enumerate([
            ("host", "Equipo", THEME["accent"]),
            ("cpu", "CPU", THEME["warning"]),
            ("ram", "RAM", THEME["purple"]),
            ("admin", "Privilegios", THEME["success"] if is_admin() else THEME["warning"]),
        ]):
            self.cards_frame.grid_columnconfigure(idx, weight=1)
            c = ctk.CTkFrame(self.cards_frame, fg_color=THEME["bg_card"], corner_radius=10, border_width=1, border_color=THEME["border"])
            c.grid(row=0, column=idx, sticky="ew", padx=4)
            ctk.CTkLabel(c, text=lbl, font=ctk.CTkFont(size=11), text_color=THEME["text_muted"]).pack(anchor="w", padx=10, pady=(8, 0))
            val = ctk.CTkLabel(c, text="—", font=ctk.CTkFont(size=15, weight="bold"), text_color=col)
            val.pack(anchor="w", padx=10, pady=(0, 8))
            self.stat_labels[k] = val

        self.stat_labels["host"].configure(text=platform.node() or "PC")
        self.stat_labels["admin"].configure(text="Administrador" if is_admin() else "Usuario")

    def run_diag(self):
        def _work(_cancel):
            lines = [
                f"Equipo: {platform.node()}",
                f"Sistema: {platform.system()} {platform.release()} ({platform.version()})",
                f"Arquitectura: {platform.machine()}",
                f"Administrador: {'Sí' if is_admin() else 'No'}",
            ]
            cpu_txt, ram_txt = "N/A", "N/A"
            if HAS_PSUTIL:
                cpu = psutil.cpu_percent(interval=0.5)
                mem = psutil.virtual_memory()
                cpu_txt = f"{cpu:.1f}%"
                ram_txt = f"{mem.percent:.1f}% ({mem.used // (1024**3)}/{mem.total // (1024**3)} GB)"
                lines.append(f"CPU: {cpu_txt} ({psutil.cpu_count(logical=True)} hilos)")
                lines.append(f"RAM: {ram_txt}")
            else:
                lines.append("Nota: Instala 'psutil' para métricas exactas de CPU/RAM en vivo.")
            return lines, cpu_txt, ram_txt

        def _done(res, err):
            if err:
                self.log(f"ERROR: {err}")
                return
            lines, cpu_txt, ram_txt = res
            self.stat_labels["cpu"].configure(text=cpu_txt)
            self.stat_labels["ram"].configure(text=ram_txt)
            for l in lines:
                self.log(l)

        self.app.runner.run("Diagnóstico rápido...", _work, _done)

    def show_drives(self):
        def _work(_cancel):
            out = []
            for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
                p = Path(f"{letter}:\\")
                if p.exists():
                    try:
                        total, used, free = shutil.disk_usage(p)
                        out.append(f"{letter}:\\  Total: {total/(1024**3):.1f} GB | Usado: {used/(1024**3):.1f} GB | Libre: {free/(1024**3):.1f} GB")
                    except Exception:
                        out.append(f"{letter}:\\  (No accesible)")
            return out

        self.app.runner.run("Leyendo unidades...", _work, lambda res, err: [self.log(x) for x in (res or [])])

    def show_ip(self):
        self.app.runner.run("Consultando ipconfig...", lambda _c: run_hidden(["ipconfig"], timeout=30, encoding=get_oem_encoding()).stdout.strip(), lambda res, err: self.log(str(res or err)))


# ==============================================================================
# MODULE 1: APPVAULT
# ==============================================================================
class AppVaultView(BaseModuleView):
    module_key = "appvault"
    badge_code = "AV"
    title_es = "AppVault"
    title_en = "AppVault"
    desc_es = "Escanea aplicaciones instaladas (Winget), exporta manifiesto .appvault y carga para restaurar."
    desc_en = "Scans installed apps (Winget), exports .appvault manifest, and loads for restore."

    def build_controls(self):
        row = ctk.CTkFrame(self.controls, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=12)

        ctk.CTkButton(row, text="Analizar apps (Winget)", fg_color=self.accent, text_color="#020617", hover_color="#0ea5e9", command=self.scan_apps).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="Exportar .appvault", fg_color="#1d4ed8", hover_color="#1e40af", command=self.export_vault).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="Restaurar .appvault", fg_color="#0f766e", hover_color="#0d9488", command=self.restore_vault).pack(side="left")

        self.last_apps: list[str] = []

    def scan_apps(self):
        def _work(_cancel):
            cp = run_hidden(["winget", "list", "--accept-source-agreements"], timeout=90)
            text = cp.stdout if cp.stdout else cp.stderr
            return [ln for ln in text.splitlines() if ln.strip()]

        def _done(res, err):
            if err:
                self.log(f"ERROR al escanear: {err}")
                return
            self.last_apps = res or []
            self.log(f"Total líneas detectadas: {len(self.last_apps)}")
            for ln in self.last_apps[:60]:
                self.log(ln)
            if len(self.last_apps) > 60:
                self.log(f"... ({len(self.last_apps) - 60} más)")

        self.app.runner.run("AppVault: Escaneando Winget...", _work, _done)

    def export_vault(self):
        if not self.last_apps:
            self.log("Primero pulsa 'Analizar apps (Winget)'.")
            return
        path = filedialog.asksaveasfilename(
            defaultextension=".appvault",
            initialfile=f"backup_{platform.node()}.appvault",
            filetypes=[("AppVault", "*.appvault"), ("Text", "*.txt")],
        )
        if not path:
            return
        if self.app.dry_run.get():
            self.log(f"[DRY-RUN] Guardaría {len(self.last_apps)} líneas en {path}")
            return
        Path(path).write_text("\n".join(self.last_apps), encoding="utf-8")
        self.log(f"Paquete exportado correctamente: {path}")

    def restore_vault(self):
        path = filedialog.askopenfilename(filetypes=[("AppVault", "*.appvault"), ("Text", "*.txt"), ("All", "*.*")])
        if not path:
            return
        lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
        self.log(f"Cargado {path} ({len(lines)} líneas).")
        if self.app.dry_run.get():
            self.log("[DRY-RUN] Simulación activa: no se ejecutó winget install.")
            return
        self.log("Listo para restauración selectiva (revisa los IDs en el registro).")


# ==============================================================================
# MODULE 2: DISKRESCUE
# ==============================================================================
class DiskRescueView(BaseModuleView):
    module_key = "diskrescue"
    badge_code = "DR"
    title_es = "DiskRescue"
    title_en = "DiskRescue"
    desc_es = "Diagnóstico SMART/unidades, copia de rescate tolerante a errores y reparación ACL (C:\\ protegido)."
    desc_en = "SMART/drive diagnostics, fault-tolerant rescue copy, and ACL repair (C:\\ protected)."

    def build_controls(self):
        r1 = ctk.CTkFrame(self.controls, fg_color="transparent")
        r1.pack(fill="x", padx=12, pady=(12, 6))

        ctk.CTkLabel(r1, text="Unidad / Carpeta:", text_color=THEME["text_muted"]).pack(side="left", padx=(0, 6))
        self.drive_var = ctk.StringVar(value="D:\\")
        ctk.CTkEntry(r1, textvariable=self.drive_var, width=220, fg_color=THEME["bg_input"]).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r1, text="Examinar...", width=95, fg_color="#334155", hover_color="#475569", command=self.pick_src).pack(side="left")

        r2 = ctk.CTkFrame(self.controls, fg_color="transparent")
        r2.pack(fill="x", padx=12, pady=(0, 12))

        ctk.CTkButton(r2, text="Diagnóstico SMART", fg_color=THEME["warning"], text_color="#020617", hover_color="#d97706", command=self.check_smart).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r2, text="Listar discos físicos", fg_color="#1d4ed8", hover_color="#1e40af", command=self.list_physical_disks).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r2, text="Copia de rescate", fg_color="#0f766e", hover_color="#0d9488", command=self.rescue_copy).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r2, text="Reparar permisos ACL", fg_color="#b91c1c", hover_color="#dc2626", command=self.repair_acl).pack(side="left")

    def pick_src(self):
        p = filedialog.askdirectory()
        if p:
            self.drive_var.set(p)

    def check_smart(self):
        self.app.runner.run(
            "DiskRescue: Consultando SMART...",
            lambda _c: run_powershell("Get-PhysicalDisk | Select-Object DeviceId, FriendlyName, MediaType, HealthStatus, OperationalStatus, Size | Format-Table -AutoSize").stdout.strip(),
            lambda res, err: self.log(str(res or err)),
        )

    def list_physical_disks(self):
        self.app.runner.run(
            "DiskRescue: Listando discos...",
            lambda _c: run_powershell("Get-Disk | Select-Object Number, FriendlyName, BusType, PartitionStyle, @{N='SizeGB';E={[math]::Round($_.Size/1GB,2)}} | Format-Table -AutoSize").stdout.strip(),
            lambda res, err: self.log(str(res or err)),
        )

    def rescue_copy(self):
        src = Path(self.drive_var.get().strip())
        if not src.exists():
            self.log(f"Origen no válido: {src}")
            return
        dst_dir = filedialog.askdirectory(title="Selecciona carpeta de destino para la copia de rescate")
        if not dst_dir:
            return
        dst = Path(dst_dir)

        def _work(cancel_ev):
            copied, errors = 0, 0
            for root, _dirs, files in os.walk(src):
                if cancel_ev.is_set():
                    break
                rel = Path(root).relative_to(src)
                target_root = dst / rel
                if not self.app.dry_run.get():
                    target_root.mkdir(parents=True, exist_ok=True)
                for fn in files:
                    if cancel_ev.is_set():
                        break
                    s_file = Path(root) / fn
                    d_file = target_root / fn
                    if self.app.dry_run.get():
                        copied += 1
                        continue
                    try:
                        shutil.copy2(s_file, d_file)
                        copied += 1
                    except Exception as e:
                        errors += 1
                        self.log(f"[OMITIDO] {s_file}: {e}")
            return copied, errors

        def _done(res, err):
            if err:
                self.log(f"ERROR: {err}")
                return
            copied, errors = res
            prefix = "[DRY-RUN] " if self.app.dry_run.get() else ""
            self.log(f"{prefix}Copia finalizada. Archivos: {copied} | Errores omitidos: {errors}")

        self.app.runner.run("DiskRescue: Copia de rescate...", _work, _done)

    def repair_acl(self):
        target = self.drive_var.get().strip()
        if not target:
            return
        if target.upper().startswith("C:\\"):
            messagebox.showwarning("Disco protegido", "Por seguridad, no se ejecuta ACL masivo sobre la raíz de C:\\.")
            return
        if not self.confirm_action(f'takeown /f "{target}" /r /d y  +  icacls "{target}" /grant Administrators:F /t'):
            return
        if not is_admin():
            self.log("Esta operación requiere privilegios de Administrador.")
            return

        def _work(_c):
            cp1 = run_hidden(["takeown", "/f", target, "/r", "/d", "y"], timeout=180)
            cp2 = run_hidden(["icacls", target, "/grant", "Administrators:F", "/t", "/c"], timeout=180)
            return (cp1.stdout + "\n" + cp2.stdout).strip()

        self.app.runner.run("DiskRescue: Reparando ACL...", _work, lambda res, err: self.log(str(res or err)))


# ==============================================================================
# MODULE 3: NETBACKUP (+ DNS/LATENCY, SPOOLER, RESET IP/WINSOCK)
# ==============================================================================
class NetBackupView(BaseModuleView):
    module_key = "netbackup"
    badge_code = "NB"
    title_es = "NetBackup y Red"
    title_en = "NetBackup & Network"
    desc_es = "Adaptadores IPv4/DNS/Gateway, scripts .bat, cambio DNS, diagnóstico DNS/latencia, cola de impresión y resets IP/Winsock."
    desc_en = "IPv4/DNS/Gateway adapters, .bat scripts, DNS switching, DNS/latency check, Print Spooler, and IP/Winsock resets."

    def build_controls(self):
        r1 = ctk.CTkFrame(self.controls, fg_color="transparent")
        r1.pack(fill="x", padx=12, pady=(12, 6))

        ctk.CTkButton(r1, text="Escanear adaptadores", fg_color=THEME["success"], text_color="#020617", hover_color="#16a34a", command=self.scan_net).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r1, text="Exportar respaldo .bat", fg_color="#1d4ed8", hover_color="#1e40af", command=self.export_bat).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r1, text="Renovar DHCP (flushdns)", fg_color="#0f766e", hover_color="#0d9488", command=self.flush_dns).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r1, text="Diagnóstico DNS y latencia", fg_color="#1f6aa5", hover_color="#1d4ed8", command=self.diag_dns_latency).pack(side="left")

        r2 = ctk.CTkFrame(self.controls, fg_color="transparent")
        r2.pack(fill="x", padx=12, pady=(0, 6))
        self.iface_var = ctk.StringVar(value="Ethernet")
        self.dns1_var = ctk.StringVar(value="1.1.1.1")
        self.dns2_var = ctk.StringVar(value="8.8.8.8")
        ctk.CTkLabel(r2, text="Interfaz:", text_color=THEME["text_muted"]).pack(side="left", padx=(0, 4))
        ctk.CTkEntry(r2, textvariable=self.iface_var, width=130, fg_color=THEME["bg_input"]).pack(side="left", padx=(0, 10))
        ctk.CTkLabel(r2, text="DNS 1:", text_color=THEME["text_muted"]).pack(side="left", padx=(0, 4))
        ctk.CTkEntry(r2, textvariable=self.dns1_var, width=110, fg_color=THEME["bg_input"]).pack(side="left", padx=(0, 8))
        ctk.CTkLabel(r2, text="DNS 2:", text_color=THEME["text_muted"]).pack(side="left", padx=(0, 4))
        ctk.CTkEntry(r2, textvariable=self.dns2_var, width=110, fg_color=THEME["bg_input"]).pack(side="left", padx=(0, 10))
        ctk.CTkButton(r2, text="Aplicar DNS", fg_color="#b45309", hover_color="#92400e", command=self.apply_dns).pack(side="left")

        r3 = ctk.CTkFrame(self.controls, fg_color="transparent")
        r3.pack(fill="x", padx=12, pady=(0, 12))
        ctk.CTkButton(r3, text="Reiniciar cola de impresión (Spooler)", fg_color="#b45309", hover_color="#92400e", command=self.restart_spooler).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r3, text="Reset IP Stack (netsh)", fg_color="#b91c1c", hover_color="#dc2626", command=self.reset_ip).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r3, text="Reset Winsock (netsh)", fg_color="#b91c1c", hover_color="#dc2626", command=self.reset_winsock).pack(side="left")

    def scan_net(self):
        self.app.runner.run(
            "NetBackup: Escaneando red...",
            lambda _c: run_powershell("Get-NetIPConfiguration | Select-Object InterfaceAlias, IPv4Address, IPv4DefaultGateway, DNSServer | Format-List").stdout.strip(),
            lambda res, err: self.log(str(res or err)),
        )

    def diag_dns_latency(self):
        cmd = [
            "powershell", "-NoProfile", "-Command",
            "Resolve-DnsName github.com -ErrorAction SilentlyContinue | Select-Object -First 3 | Format-Table -AutoSize; "
            "Test-Connection 1.1.1.1,8.8.8.8 -Count 2 -ErrorAction SilentlyContinue | Format-Table Address,Latency -AutoSize"
        ]
        if self.app.dry_run.get():
            self.log(f"[DRY-RUN] {' '.join(cmd)}")
            return
        self.app.runner.stream_cmd("Diagnóstico DNS y latencia", cmd, self.log)

    def export_bat(self):
        iface = self.iface_var.get().strip() or "Ethernet"
        dns1 = self.dns1_var.get().strip() or "1.1.1.1"
        dns2 = self.dns2_var.get().strip() or "8.8.8.8"
        bat = (
            "@echo off\n"
            f"rem Respaldo generado por {APP_NAME} v{APP_VERSION} ({APP_AUTHOR})\n"
            f'netsh interface ipv4 set dns name="{iface}" static {dns1} primary\n'
            f'netsh interface ipv4 add dns name="{iface}" {dns2} index=2\n'
            "ipconfig /flushdns\n"
            "pause\n"
        )
        path = filedialog.asksaveasfilename(defaultextension=".bat", initialfile=f"netbackup_{iface}.bat", filetypes=[("Batch", "*.bat")])
        if not path:
            return
        if self.app.dry_run.get():
            self.log(f"[DRY-RUN] Generaría script .bat en {path}:\n{bat}")
            return
        Path(path).write_text(bat, encoding="utf-8")
        self.log(f"Script .bat exportado: {path}")

    def flush_dns(self):
        if self.app.dry_run.get():
            self.log("[DRY-RUN] Ejecutaría: ipconfig /flushdns")
            return
        self.app.runner.run("NetBackup: Limpiando caché DNS...", lambda _c: run_hidden(["ipconfig", "/flushdns"], encoding=get_oem_encoding()).stdout, lambda r, e: self.log(str(r or e)))

    def apply_dns(self):
        iface, dns1, dns2 = self.iface_var.get().strip(), self.dns1_var.get().strip(), self.dns2_var.get().strip()
        if not self.confirm_action(f"Aplicar DNS {dns1}, {dns2} en '{iface}'"):
            return
        if not is_admin():
            self.log("Se requieren permisos de Administrador para modificar DNS.")
            return

        def _work(_c):
            c1 = run_hidden(["netsh", "interface", "ipv4", "set", "dns", f"name={iface}", "static", dns1, "primary"])
            c2 = run_hidden(["netsh", "interface", "ipv4", "add", "dns", f"name={iface}", dns2, "index=2"])
            return (c1.stdout + c1.stderr + "\n" + c2.stdout + c2.stderr).strip()

        self.app.runner.run("NetBackup: Aplicando DNS...", _work, lambda r, e: self.log(str(r or e) or "DNS actualizado."))

    def restart_spooler(self):
        if not self.confirm_action("Restart-Service Spooler -Force"):
            return
        self.app.runner.stream_cmd(
            "Reiniciar Spooler",
            ["powershell", "-NoProfile", "-Command", "Restart-Service Spooler -Force"],
            self.log,
        )

    def reset_ip(self):
        if not self.confirm_action("netsh int ip reset (requiere reiniciar Windows)"):
            return
        self.app.runner.stream_cmd("Reset IP Stack", ["netsh", "int", "ip", "reset"], self.log)

    def reset_winsock(self):
        if not self.confirm_action("netsh winsock reset (requiere reiniciar Windows)"):
            return
        self.app.runner.stream_cmd("Reset Winsock", ["netsh", "winsock", "reset"], self.log)


# ==============================================================================
# MODULE 4: ORGANIZADOR
# ==============================================================================
CATEGORIES = {
    "Documentos": {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".csv", ".odt", ".rtf"},
    "Imagenes": {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp", ".svg", ".ico", ".tiff"},
    "Videos": {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm"},
    "Audio": {".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"},
    "Comprimidos": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Instaladores": {".exe", ".msi", ".bat", ".cmd", ".ps1"},
}


class OrganizadorView(BaseModuleView):
    module_key = "organizador"
    badge_code = "OD"
    title_es = "Organizador de Documentos"
    title_en = "Document Organizer"
    desc_es = "Clasificación por categoría o fecha, duplicados SHA-256, limpieza de carpetas vacías y Deshacer."
    desc_en = "Category/date sorting, SHA-256 duplicate finder, empty folder cleanup, and Undo."

    def build_controls(self):
        r1 = ctk.CTkFrame(self.controls, fg_color="transparent")
        r1.pack(fill="x", padx=12, pady=(12, 6))

        ctk.CTkLabel(r1, text="Carpeta:", text_color=THEME["text_muted"]).pack(side="left", padx=(0, 6))
        self.dir_var = ctk.StringVar(value=str(Path.home() / "Downloads"))
        ctk.CTkEntry(r1, textvariable=self.dir_var, width=320, fg_color=THEME["bg_input"]).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r1, text="Examinar...", width=95, fg_color="#334155", hover_color="#475569", command=self.pick_dir).pack(side="left", padx=(0, 8))

        self.mode_var = ctk.StringVar(value="Categoría")
        ctk.CTkOptionMenu(r1, values=["Categoría", "Fecha (Año-Mes)"], variable=self.mode_var, width=150).pack(side="left")

        r2 = ctk.CTkFrame(self.controls, fg_color="transparent")
        r2.pack(fill="x", padx=12, pady=(0, 12))

        ctk.CTkButton(r2, text="Organizar", fg_color=THEME["purple"], hover_color="#9333ea", command=self.organize).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r2, text="Duplicados SHA-256", fg_color="#1d4ed8", hover_color="#1e40af", command=self.find_dupes).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r2, text="Limpiar vacías", fg_color="#0f766e", hover_color="#0d9488", command=self.clean_empty).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r2, text="Deshacer último", fg_color="#b45309", hover_color="#92400e", command=self.undo_last).pack(side="left")

        self.history: list[tuple[Path, Path]] = []

    def pick_dir(self):
        p = filedialog.askdirectory()
        if p:
            self.dir_var.set(p)

    def _category_for(self, ext: str) -> str:
        ext = ext.lower()
        for name, exts in CATEGORIES.items():
            if ext in exts:
                return name
        return "Otros"

    def organize(self):
        base = Path(self.dir_var.get().strip())
        if not base.is_dir():
            self.log(f"Carpeta no válida: {base}")
            return
        by_date = (self.mode_var.get() != "Categoría")
        dry = self.app.dry_run.get()

        def _work(cancel_ev):
            moved = 0
            local_hist = []
            for item in list(base.iterdir()):
                if cancel_ev.is_set() or not item.is_file():
                    continue
                if by_date:
                    folder_name = datetime.fromtimestamp(item.stat().st_mtime).strftime("%Y-%m")
                else:
                    folder_name = self._category_for(item.suffix)
                dest_dir = base / folder_name
                dest_file = dest_dir / item.name
                if dry:
                    self.log(f"[DRY-RUN] {item.name} -> {folder_name}/{item.name}")
                    moved += 1
                else:
                    dest_dir.mkdir(exist_ok=True)
                    counter = 1
                    while dest_file.exists():
                        dest_file = dest_dir / f"{item.stem}_{counter}{item.suffix}"
                        counter += 1
                    shutil.move(str(item), str(dest_file))
                    local_hist.append((item, dest_file))
                    moved += 1
            if local_hist:
                self.history = local_hist
            return moved

        self.app.runner.run("Organizador: Clasificando...", _work, lambda r, e: self.log(f"Error: {e}" if e else f"Archivos procesados: {r}"))

    def find_dupes(self):
        base = Path(self.dir_var.get().strip())
        if not base.is_dir():
            self.log("Carpeta no válida.")
            return

        def _work(cancel_ev):
            hashes: dict[str, Path] = {}
            dupes = []
            for root, _dirs, files in os.walk(base):
                if cancel_ev.is_set():
                    break
                for fn in files:
                    if cancel_ev.is_set():
                        break
                    fp = Path(root) / fn
                    try:
                        h = hashlib.sha256()
                        with fp.open("rb") as f:
                            for chunk in iter(lambda: f.read(65536), b""):
                                h.update(chunk)
                        digest = h.hexdigest()
                        if digest in hashes:
                            dupes.append((fp, hashes[digest]))
                        else:
                            hashes[digest] = fp
                    except Exception:
                        pass
            return dupes

        def _done(res, err):
            if err:
                self.log(f"ERROR: {err}")
                return
            dupes = res or []
            self.log(f"Duplicados exactos (SHA-256) encontrados: {len(dupes)}")
            for dup, orig in dupes[:40]:
                self.log(f"  DUP: {dup}  ==  {orig}")

        self.app.runner.run("Organizador: Buscando duplicados SHA-256...", _work, _done)

    def clean_empty(self):
        base = Path(self.dir_var.get().strip())
        if not base.is_dir():
            return
        dry = self.app.dry_run.get()

        def _work(_c):
            removed = 0
            for root, dirs, files in os.walk(base, topdown=False):
                rp = Path(root)
                if rp == base:
                    continue
                if not dirs and not files:
                    if dry:
                        self.log(f"[DRY-RUN] Eliminaría vacía: {rp}")
                    else:
                        try:
                            rp.rmdir()
                        except Exception:
                            continue
                    removed += 1
            return removed

        self.app.runner.run("Organizador: Limpiando vacías...", _work, lambda r, e: self.log(f"Carpetas vacías procesadas: {r}"))

    def undo_last(self):
        if not self.history:
            self.log("No hay movimientos recientes para deshacer.")
            return
        if self.app.dry_run.get():
            self.log(f"[DRY-RUN] Desharía {len(self.history)} movimientos.")
            return
        restored = 0
        for orig, moved in reversed(self.history):
            if moved.exists() and not orig.exists():
                shutil.move(str(moved), str(orig))
                restored += 1
        self.history.clear()
        self.log(f"Deshecho: {restored} archivos devueltos a su origen.")


# ==============================================================================
# MODULE 5: SOPORTE TI (+ APPDATA/DOWNLOADS SIZES, UPTIME, DEFENDER/FIREWALL)
# ==============================================================================
class SoporteTIView(BaseModuleView):
    module_key = "soporteti"
    badge_code = "TI"
    title_es = "Soporte TI e Inventario"
    title_en = "TI Support & Inventory"
    desc_es = "Monitor CPU/RAM, inventario CSV, impresoras, ping, Winget, tamaño de AppData/Descargas y salud OS/Defender/Firewall."
    desc_en = "CPU/RAM monitor, CSV inventory, printers, ping, Winget, AppData/Downloads sizes, and OS/Defender/Firewall health."

    def build_controls(self):
        r1 = ctk.CTkFrame(self.controls, fg_color="transparent")
        r1.pack(fill="x", padx=12, pady=(12, 6))

        ctk.CTkButton(r1, text="Monitor CPU/RAM", fg_color=THEME["teal"], text_color="#020617", hover_color="#0d9488", command=self.show_monitor).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r1, text="Exportar Inventario CSV", fg_color="#1d4ed8", hover_color="#1e40af", command=self.export_csv).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r1, text="Ver Impresoras", fg_color="#0f766e", hover_color="#115e59", command=self.list_printers).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r1, text="Ping 8.8.8.8", fg_color="#15803d", hover_color="#16a34a", command=self.ping_test).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r1, text="Winget upgrade", fg_color="#4338ca", hover_color="#3730a3", command=self.winget_check).pack(side="left")

        r2 = ctk.CTkFrame(self.controls, fg_color="transparent")
        r2.pack(fill="x", padx=12, pady=(0, 12))
        ctk.CTkButton(r2, text="Auditar tamaño AppData y Descargas", fg_color="#1f6aa5", hover_color="#1d4ed8", command=self.audit_profile_sizes).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r2, text="Uptime, OS, Defender y Firewall", fg_color="#1f6aa5", hover_color="#1d4ed8", command=self.audit_system_health).pack(side="left")

    def show_monitor(self):
        def _work(_c):
            lines = [f"Host: {platform.node()}", f"OS: {platform.platform()}"]
            if HAS_PSUTIL:
                cpu = psutil.cpu_percent(interval=0.5)
                mem = psutil.virtual_memory()
                lines.append(f"CPU: {cpu:.1f}% | Núcleos lógicos: {psutil.cpu_count(logical=True)}")
                lines.append(f"RAM: {mem.percent:.1f}% ({mem.available // (1024**2)} MB libres de {mem.total // (1024**2)} MB)")
            else:
                lines.append("Instala 'psutil' (pip install psutil) para lectura en tiempo real.")
            return "\n".join(lines)

        def _done(r, e):
            self.log_section("Monitor CPU / RAM")
            self.log(str(r or e))

        self.app.runner.run("Soporte TI: Leyendo monitor...", _work, _done)

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile=f"inventario_{platform.node()}.csv", filetypes=[("CSV", "*.csv")])
        if not path:
            return
        if self.app.dry_run.get():
            self.log(f"[DRY-RUN] Exportaría inventario CSV en {path}")
            return
        rows = [
            ("Campo", "Valor"),
            ("Fecha", datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
            ("Equipo", platform.node()),
            ("Sistema", platform.platform()),
            ("Arquitectura", platform.machine()),
            ("Usuario", os.environ.get("USERNAME", "")),
        ]
        if HAS_PSUTIL:
            mem = psutil.virtual_memory()
            rows.append(("CPU %", f"{psutil.cpu_percent(interval=0.3):.1f}"))
            rows.append(("RAM Total GB", f"{mem.total / (1024**3):.2f}"))
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerows(rows)
        self.log(f"Inventario CSV guardado: {path}")

    def list_printers(self):
        def _done(r, e):
            self.log_section("Impresoras instaladas")
            self.log(str(r or e) or "No se detectaron impresoras.")

        self.app.runner.run(
            "Soporte TI: Impresoras...",
            lambda _c: run_powershell("Get-Printer | Select-Object Name, DriverName, PortName, PrinterStatus | Format-Table -AutoSize").stdout.strip(),
            _done,
        )

    def ping_test(self):
        def _done(r, e):
            self.log_section("Ping 8.8.8.8")
            self.log(str(r or e))

        self.app.runner.run(
            "Soporte TI: Ping 8.8.8.8...",
            lambda _c: run_hidden(["ping", "-n", "4", "8.8.8.8"], timeout=30, encoding=get_oem_encoding()).stdout.strip(),
            _done,
        )

    def winget_check(self):
        def _done(r, e):
            self.log_section("Winget Upgrade")
            self.log(str(r or e))

        self.app.runner.run(
            "Soporte TI: Buscando actualizaciones Winget...",
            lambda _c: (
                (lambda cp: (cp.stdout or cp.stderr or "").strip())(
                    run_hidden(["winget", "upgrade", "--accept-source-agreements"], timeout=90)
                )
            ),
            _done,
        )

    def _folder_size_mb(self, path: str, cancel_ev) -> float:
        total = 0
        for root, _dirs, files in os.walk(path):
            if cancel_ev.is_set():
                break
            for f in files:
                try:
                    total += os.path.getsize(os.path.join(root, f))
                except Exception:
                    pass
        return total / (1024 * 1024)

    def audit_profile_sizes(self):
        def _work(cancel_ev):
            user = os.environ.get("USERPROFILE", "")
            targets = [
                os.path.join(user, "Downloads"),
                os.path.join(user, r"AppData\Local"),
                os.path.join(user, r"AppData\Roaming"),
            ]
            out = []
            for tgt in targets:
                if cancel_ev.is_set():
                    break
                if os.path.isdir(tgt):
                    mb = self._folder_size_mb(tgt, cancel_ev)
                    out.append(f"{tgt}: {mb:.1f} MB")
            return out

        def _done(res, err):
            self.log_section("Tamaño AppData y Descargas")
            if err:
                self.log(f"ERROR: {err}")
            else:
                for x in (res or []):
                    self.log(x)

        self.app.runner.run(
            "Soporte TI: Midiendo AppData y Descargas...",
            _work,
            _done,
        )

    def audit_system_health(self):
        self.log_section("Uptime, OS, Defender y Firewall")
        if os.name == "nt":
            try:
                tick_ms = ctypes.windll.kernel32.GetTickCount64()
                self.log(f"Uptime real: {timedelta(milliseconds=int(tick_ms))}")
            except Exception:
                pass
        cmd = [
            "powershell", "-NoProfile", "-Command",
            "$os = Get-CimInstance Win32_OperatingSystem; "
            "$mp = Get-MpComputerStatus -ErrorAction SilentlyContinue; "
            "$fw = Get-NetFirewallProfile -ErrorAction SilentlyContinue | Select-Object Name,Enabled; "
            "Write-Output ('OS: ' + $os.Caption + ' | Build: ' + $os.BuildNumber); "
            "if ($mp) { Write-Output ('Defender RT: ' + $mp.RealTimeProtectionEnabled + ' | SigAge: ' + $mp.AntivirusSignatureAge) }; "
            "foreach ($p in $fw) { Write-Output ('Firewall ' + $p.Name + ': ' + $p.Enabled) }"
        ]
        self.app.runner.stream_cmd("Salud OS / Defender / Firewall", cmd, self.log)


# ==============================================================================
# MODULE 6: WINOPTIMIZER (+ CACHES, LOGS, STARTUP AUDIT, POWER PLANS, BCD)
# ==============================================================================
class WinOptimizerView(BaseModuleView):
    module_key = "winoptimizer"
    badge_code = "WO"
    title_es = "WinOptimizer"
    title_en = "WinOptimizer"
    desc_es = "Appx protegidos, tareas, servicios, limpieza de %TEMP%/WU/iconos/logs, auditoría de inicio, planes de energía y BCD."
    desc_en = "Protected Appx, tasks, services, %TEMP%/WU/icon/logs cleanup, startup audit, power plans, and BCD."

    def build_controls(self):
        r1 = ctk.CTkFrame(self.controls, fg_color="transparent")
        r1.pack(fill="x", padx=12, pady=(12, 6))

        ctk.CTkButton(r1, text="Listar Appx (protegidos)", fg_color=THEME["accent_blue"], hover_color="#1d4ed8", command=self.list_appx).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r1, text="Tareas programadas", fg_color="#0f766e", hover_color="#0d9488", command=self.list_tasks).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r1, text="Servicios en ejecución", fg_color="#4338ca", hover_color="#3730a3", command=self.list_services).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r1, text="Auditar inicio (Run + carpetas)", fg_color="#1f6aa5", hover_color="#1d4ed8", command=self.audit_startup).pack(side="left")

        r2 = ctk.CTkFrame(self.controls, fg_color="transparent")
        r2.pack(fill="x", padx=12, pady=(0, 6))

        ctk.CTkButton(r2, text="Limpiar temporales (%TEMP%)", fg_color="#b45309", hover_color="#92400e", command=self.clean_temp).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r2, text="Limpiar caché Windows Update", fg_color="#b45309", hover_color="#92400e", command=self.clean_wu_cache).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r2, text="Reconstruir caché iconos", fg_color="#b45309", hover_color="#92400e", command=self.rebuild_icon_cache).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r2, text="Limpiar logs CBS / WER", fg_color="#b45309", hover_color="#92400e", command=self.clean_old_logs).pack(side="left")

        r3 = ctk.CTkFrame(self.controls, fg_color="transparent")
        r3.pack(fill="x", padx=12, pady=(0, 12))

        ctk.CTkButton(r3, text="Listar planes de energía", fg_color="#0f766e", hover_color="#0d9488", command=self.list_power_plans).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r3, text="Activar Alto Rendimiento", fg_color="#b45309", hover_color="#92400e", command=self.set_high_performance).pack(side="left", padx=(0, 8))
        ctk.CTkButton(r3, text="Leer configuración BCD", fg_color="#334155", hover_color="#475569", command=self.read_bcd).pack(side="left")

    def list_appx(self):
        def _work(_c):
            cp = run_powershell("Get-AppxPackage | Select-Object -ExpandProperty Name | Sort-Object")
            names = [n.strip() for n in cp.stdout.splitlines() if n.strip()]
            out = []
            for n in names[:80]:
                tag = "[PROTEGIDA] " if any(n.startswith(p) for p in PROTECTED_APPX_PREFIXES) else "            "
                out.append(f"{tag}{n}")
            return "\n".join(out)

        self.app.runner.run("WinOptimizer: Listando Appx...", _work, lambda r, e: self.log(str(r or e)))

    def list_tasks(self):
        self.app.runner.run(
            "WinOptimizer: Tareas programadas...",
            lambda _c: run_powershell("Get-ScheduledTask | Where-Object {$_.State -eq 'Ready'} | Select-Object -First 40 TaskName, TaskPath | Format-Table -AutoSize").stdout.strip(),
            lambda r, e: self.log(str(r or e)),
        )

    def list_services(self):
        self.app.runner.run(
            "WinOptimizer: Servicios...",
            lambda _c: run_powershell("Get-Service | Where-Object {$_.Status -eq 'Running'} | Select-Object -First 40 Name, DisplayName | Format-Table -AutoSize").stdout.strip(),
            lambda r, e: self.log(str(r or e)),
        )

    def audit_startup(self):
        if not HAS_WINREG:
            self.log("winreg no está disponible en este entorno.")
            return

        def _work(_c):
            out = []
            roots = [
                (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", "HKCU Run"),
                (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run", "HKLM Run"),
            ]
            for hive, subkey, label in roots:
                try:
                    with winreg.OpenKey(hive, subkey) as k:
                        i = 0
                        while True:
                            name, val, _ = winreg.EnumValue(k, i)
                            out.append(f"[{label}] {name} = {val}")
                            i += 1
                except OSError:
                    pass
            startup_dirs = [
                os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs\Startup"),
                r"C:\ProgramData\Microsoft\Windows\Start Menu\Programs\StartUp",
            ]
            for d in startup_dirs:
                if os.path.isdir(d):
                    for item in os.listdir(d):
                        out.append(f"[Carpeta] {item}")
            return out

        self.app.runner.run("WinOptimizer: Auditando inicio...", _work, lambda res, err: [self.log(x) for x in (res or [])])

    def clean_temp(self):
        temp_dir = Path(os.environ.get("TEMP", ""))
        if not temp_dir.exists():
            self.log("No se encontró %TEMP%.")
            return
        dry = self.app.dry_run.get()

        def _work(_c):
            removed, skipped = 0, 0
            for item in temp_dir.iterdir():
                if dry:
                    removed += 1
                    continue
                try:
                    if item.is_dir():
                        shutil.rmtree(item, ignore_errors=False)
                    else:
                        item.unlink()
                    removed += 1
                except Exception:
                    skipped += 1
            return removed, skipped

        def _done(res, err):
            if err:
                self.log(f"ERROR: {err}")
                return
            rem, sk = res
            prefix = "[DRY-RUN] " if dry else ""
            self.log(f"{prefix}Temporales procesados: {rem} | Omitidos (en uso): {sk}")

        self.app.runner.run("WinOptimizer: Limpiando %TEMP%...", _work, _done)

    def clean_wu_cache(self):
        target = r"C:\Windows\SoftwareDistribution\Download"
        if not self.confirm_action(f"Detener wuauserv, limpiar {target} y reiniciar wuauserv"):
            return

        def _work(_c):
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) if os.name == "nt" else 0
            subprocess.run(["net", "stop", "wuauserv"], creationflags=flags, check=False)
            removed = 0
            if os.path.isdir(target):
                for name in os.listdir(target):
                    p = os.path.join(target, name)
                    try:
                        shutil.rmtree(p) if os.path.isdir(p) else os.remove(p)
                        removed += 1
                    except Exception:
                        pass
            subprocess.run(["net", "start", "wuauserv"], creationflags=flags, check=False)
            return removed

        self.app.runner.run("WinOptimizer: Limpiando Windows Update...", _work, lambda r, e: self.log(f"ERROR: {e}" if e else f"SoftwareDistribution limpiado ({r} elementos)."))

    def rebuild_icon_cache(self):
        explorer_dir = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "Windows", "Explorer")
        if not self.confirm_action(f"Reiniciar explorer.exe y borrar iconcache_*.db en {explorer_dir}"):
            return

        def _work(_c):
            flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) if os.name == "nt" else 0
            subprocess.run(["taskkill", "/f", "/im", "explorer.exe"], creationflags=flags, check=False)
            deleted = 0
            if os.path.isdir(explorer_dir):
                for fname in os.listdir(explorer_dir):
                    if fname.startswith("iconcache") and fname.endswith(".db"):
                        try:
                            os.remove(os.path.join(explorer_dir, fname))
                            deleted += 1
                        except Exception:
                            pass
            subprocess.run(["ie4uinit.exe", "-show"], creationflags=flags, check=False)
            subprocess.Popen(["explorer.exe"], creationflags=flags)
            return deleted

        self.app.runner.run("WinOptimizer: Reconstruyendo iconos...", _work, lambda r, e: self.log(f"ERROR: {e}" if e else f"Caché de iconos reconstruida ({r} archivos)."))

    def clean_old_logs(self):
        paths = [r"C:\Windows\Logs\CBS", r"C:\Windows\Temp"]
        if not self.confirm_action("Eliminar archivos .log/.etl/.tmp antiguos en CBS y Windows\\Temp"):
            return

        def _work(_c):
            count = 0
            for base in paths:
                if not os.path.isdir(base):
                    continue
                for root, _dirs, files in os.walk(base):
                    for f in files:
                        if f.lower().endswith((".log", ".etl", ".tmp")):
                            try:
                                os.remove(os.path.join(root, f))
                                count += 1
                            except Exception:
                                pass
            return count

        self.app.runner.run("WinOptimizer: Limpiando logs CBS/WER...", _work, lambda r, e: self.log(f"ERROR: {e}" if e else f"Logs/temporales eliminados: {r}."))

    def list_power_plans(self):
        self.app.runner.stream_cmd("Planes de energía", ["powercfg", "/list"], self.log)

    def set_high_performance(self):
        guid = "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"
        if not self.confirm_action(f"Activar plan High performance ({guid})"):
            return
        self.app.runner.stream_cmd("Alto Rendimiento", ["powercfg", "/setactive", guid], self.log)

    def read_bcd(self):
        if self.app.dry_run.get():
            self.log("[DRY-RUN] bcdedit /enum {current}")
            return
        self.app.runner.stream_cmd("Lectura BCD", ["bcdedit", "/enum", "{current}"], self.log)


# ==============================================================================
# MODULE 7: INTEGRIDAD OS (FROM WINCORE LAB)
# ==============================================================================
class IntegridadOSView(BaseModuleView):
    module_key = "integridad"
    badge_code = "OS"
    title_es = "Integridad OS"
    title_en = "OS Integrity"
    desc_es = "Verificación y reparación lógica de Windows: DISM CheckHealth/RestoreHealth, SFC /scannow y CHKDSK C: /scan."
    desc_en = "Logical Windows verification and repair: DISM CheckHealth/RestoreHealth, SFC /scannow and CHKDSK C: /scan."

    def build_controls(self):
        row = ctk.CTkFrame(self.controls, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=12)

        ctk.CTkButton(row, text="DISM CheckHealth", fg_color="#1f6aa5", hover_color="#1d4ed8", command=lambda: self._run_int("DISM CheckHealth", ["DISM", "/Online", "/Cleanup-Image", "/CheckHealth"], False)).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="DISM RestoreHealth", fg_color="#b45309", hover_color="#92400e", command=lambda: self._run_int("DISM RestoreHealth", ["DISM", "/Online", "/Cleanup-Image", "/RestoreHealth"], True)).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="SFC /scannow", fg_color="#b45309", hover_color="#92400e", command=lambda: self._run_int("SFC Scannow", ["sfc", "/scannow"], True)).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="CHKDSK C: /scan", fg_color="#0f766e", hover_color="#0d9488", command=lambda: self._run_int("CHKDSK C: /scan", ["chkdsk", "C:", "/scan"], False)).pack(side="left")

    def _run_int(self, label: str, cmd: list[str], needs_confirm: bool):
        cmd_str = " ".join(cmd)
        if needs_confirm:
            if not self.confirm_action(f"{label}: {cmd_str}"):
                return
        elif self.app.dry_run.get():
            self.log(f"[DRY-RUN] {label}: {cmd_str}")
            return
        self.app.runner.stream_cmd(label, cmd, self.log)


# ==============================================================================
# MAIN SHELL APPLICATION
# ==============================================================================
# ==============================================================================
# MODULE 8: DRIVERS (INVENTORY, ERRORS, PNPUTIL EXPORT)
# ==============================================================================
class DriversView(BaseModuleView):
    module_key = "drivers"
    badge_code = "DV"
    title_es = "Drivers y Dispositivos"
    title_en = "Drivers & Devices"
    desc_es = "Inventario de controladores firmados, detección de fallos PnP y exportación de respaldo con pnputil."
    desc_en = "Signed driver inventory, PnP error detection, and driver backup export via pnputil."

    def build_controls(self):
        row = ctk.CTkFrame(self.controls, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=12)

        ctk.CTkButton(row, text="Inventario drivers", fg_color=self.accent, text_color="#020617", hover_color="#0891b2", command=self.list_drivers).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="Dispositivos con error", fg_color=THEME["danger"], hover_color="#dc2626", command=self.list_errors).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="Paquetes OEM (pnputil)", fg_color="#1d4ed8", hover_color="#1e40af", command=self.enum_packages).pack(side="left", padx=(0, 8))
        ctk.CTkButton(row, text="Exportar respaldo drivers", fg_color="#0f766e", hover_color="#0d9488", command=self.export_drivers).pack(side="left")

    def list_drivers(self):
        def _done(r, e):
            self.log_section("Inventario de Drivers Firmados")
            self.log(str(r or e))

        self.app.runner.run(
            "Drivers: Consultando inventario...",
            lambda _c: run_powershell(
                "Get-CimInstance Win32_PnPSignedDriver | Where-Object {$_.DeviceName} | "
                "Select-Object -First 80 DeviceName, DriverVersion, DriverDate, Manufacturer | Format-Table -AutoSize"
            ).stdout.strip(),
            _done,
        )

    def list_errors(self):
        def _done(r, e):
            self.log_section("Dispositivos con Error PnP")
            self.log(str(r or e) or "Sin dispositivos con error detectados.")

        self.app.runner.run(
            "Drivers: Buscando errores PnP...",
            lambda _c: run_powershell(
                "Get-CimInstance Win32_PnPEntity | Where-Object {$_.ConfigManagerErrorCode -ne 0} | "
                "Select-Object Name, Status, ConfigManagerErrorCode, PNPDeviceID | Format-Table -AutoSize"
            ).stdout.strip(),
            _done,
        )

    def enum_packages(self):
        def _done(r, e):
            self.log_section("Paquetes OEM (pnputil /enum-drivers)")
            self.log(str(r or e))

        self.app.runner.run(
            "Drivers: Enumerando paquetes OEM...",
            lambda _c: run_hidden(["pnputil", "/enum-drivers"], timeout=60, encoding=get_oem_encoding()).stdout.strip(),
            _done,
        )

    def export_drivers(self):
        dest = filedialog.askdirectory(title="Selecciona carpeta para respaldar drivers")
        if not dest:
            return
        if not self.confirm_action(f'pnputil /export-driver * "{dest}"'):
            return
        if not is_admin():
            self.log("Exportar drivers requiere privilegios de Administrador.")
            return
        self.log_section(f"Exportando Drivers a {dest}")
        self.app.runner.stream_cmd(
            "Exportar drivers",
            ["pnputil", "/export-driver", "*", dest],
            self.log,
        )


NAV_ITEMS = [
    ("dashboard", DashboardView, "nav.dashboard", "nav.dashboard_tip"),
    ("appvault", AppVaultView, "nav.appvault", "nav.appvault_tip"),
    ("diskrescue", DiskRescueView, "nav.diskrescue", "nav.diskrescue_tip"),
    ("netbackup", NetBackupView, "nav.netbackup", "nav.netbackup_tip"),
    ("organizador", OrganizadorView, "nav.organizador", "nav.organizador_tip"),
    ("soporteti", SoporteTIView, "nav.soporteti", "nav.soporteti_tip"),
    ("winoptimizer", WinOptimizerView, "nav.winoptimizer", "nav.winoptimizer_tip"),
    ("integridad", IntegridadOSView, "nav.integridad", "nav.integridad_tip"),
    ("drivers", DriversView, "nav.drivers", "nav.drivers_tip"),
]


class LabToolsWindApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        set_app_user_model_id()

        self.lang = "ES"
        self.dry_run = tk.BooleanVar(value=True)
        self.session_entries: list[tuple[str, str, str]] = []
        self.views: dict[str, BaseModuleView] = {}
        self.nav_buttons: dict[str, tuple[ctk.CTkButton, str, str]] = {}

        self.title(f"{APP_NAME} v{APP_VERSION} — {APP_AUTHOR}")
        self.geometry("1320x820")
        self.minsize(1060, 680)
        self.configure(fg_color=THEME["bg_root"])

        ico = resource_path("assets/suite.ico")
        if ico.exists():
            try:
                self.iconbitmap(str(ico))
            except Exception:
                pass

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._build_topbar()
        self._build_sidebar()
        self._build_stage()
        self._build_statusbar()
        self._init_views()

        self.set_language("ES")
        self.select_view("dashboard")
        self.after(1500, self._check_updates_async)

    def _build_topbar(self):
        top = ctk.CTkFrame(self, height=48, corner_radius=0, fg_color=THEME["bg_sidebar"])
        top.grid(row=0, column=0, columnspan=2, sticky="ew")
        top.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            top, text=f"  {APP_NAME}", font=ctk.CTkFont(size=18, weight="bold"), text_color=THEME["accent"]
        ).grid(row=0, column=0, padx=(12, 8), pady=10, sticky="w")

        ctk.CTkLabel(
            top, text=f"v{APP_VERSION}  •  {APP_AUTHOR}  •  {GITHUB_URL}", font=ctk.CTkFont(size=11), text_color=THEME["text_muted"]
        ).grid(row=0, column=1, padx=4, pady=10, sticky="w")

        self.sw_dry = ctk.CTkSwitch(
            top, text=t("shell.dry_run", self.lang), variable=self.dry_run,
            progress_color=THEME["warning"], font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.sw_dry.grid(row=0, column=2, padx=14, pady=10, sticky="e")
        HoverTooltip(self.sw_dry, lambda: t("shell.dry_run_tip", self.lang))

    def _build_sidebar(self):
        sb = ctk.CTkFrame(self, width=230, corner_radius=0, fg_color=THEME["bg_sidebar"])
        sb.grid(row=1, column=0, rowspan=2, sticky="nsew")
        sb.grid_rowconfigure(20, weight=1)

        for idx, (key, _cls, lbl_key, tip_key) in enumerate(NAV_ITEMS, start=1):
            accent = MODULE_ACCENTS.get(key, THEME["accent"])
            btn = ctk.CTkButton(
                sb, text="", anchor="w", height=40, corner_radius=9,
                fg_color="transparent", hover_color="#1e293b",
                font=ctk.CTkFont(size=13, weight="bold"),
                command=lambda k=key: self.select_view(k),
            )
            btn.grid(row=idx, column=0, padx=12, pady=3, sticky="ew")
            HoverTooltip(btn, lambda tk_key=tip_key: t(tk_key, self.lang))
            self.nav_buttons[key] = (btn, lbl_key, accent)

        self.btn_help = ctk.CTkButton(
            sb, text="", anchor="w", height=34, corner_radius=8,
            fg_color="#1e293b", hover_color="#334155",
            command=self.open_help,
        )
        self.btn_help.grid(row=19, column=0, padx=12, pady=(10, 4), sticky="ew")

        admin_ok = is_admin()
        self.lbl_admin = ctk.CTkLabel(
            sb, text="", text_color=THEME["success"] if admin_ok else THEME["warning"],
            font=ctk.CTkFont(size=12, weight="bold"),
        )
        self.lbl_admin.grid(row=21, column=0, padx=18, pady=(8, 4), sticky="w")

        self.btn_uac = None
        if not admin_ok:
            self.btn_uac = ctk.CTkButton(
                sb, text="", height=32, fg_color="#b45309", hover_color="#92400e",
                command=lambda: (relaunch_as_admin(), self.destroy()),
            )
            self.btn_uac.grid(row=22, column=0, padx=14, pady=(0, 8), sticky="ew")
            HoverTooltip(self.btn_uac, lambda: t("shell.uac_tip", self.lang))

        seg = ctk.CTkSegmentedButton(sb, values=["ES", "EN"], command=self.set_language)
        seg.set(self.lang)
        seg.grid(row=23, column=0, padx=14, pady=(4, 18), sticky="ew")

    def _build_stage(self):
        self.stage = ctk.CTkFrame(self, fg_color="transparent")
        self.stage.grid(row=1, column=1, sticky="nsew", padx=12, pady=(10, 6))
        self.stage.grid_columnconfigure(0, weight=1)
        self.stage.grid_rowconfigure(0, weight=1)

    def _build_statusbar(self):
        bar = ctk.CTkFrame(self, height=36, corner_radius=0, fg_color=THEME["bg_sidebar"])
        bar.grid(row=2, column=1, sticky="ew")
        bar.grid_columnconfigure(0, weight=1)

        self.lbl_status = ctk.CTkLabel(bar, text="", font=ctk.CTkFont(size=12), text_color=THEME["text_muted"])
        self.lbl_status.grid(row=0, column=0, padx=14, pady=6, sticky="w")

        self.btn_cancel = ctk.CTkButton(
            bar, text="Cancelar", width=80, height=24, fg_color="#334155", hover_color="#475569",
            command=lambda: self.runner.request_cancel(),
        )
        self.btn_cancel.grid(row=0, column=1, padx=(0, 8), pady=6, sticky="e")

        self.progress = ctk.CTkProgressBar(bar, width=220, height=10, progress_color=THEME["accent"])
        self.progress.set(0)
        self.progress.grid(row=0, column=2, padx=(0, 14), pady=6, sticky="e")

        self.runner = TaskRunner(self, self.progress, self.lbl_status)

    def _init_views(self):
        for key, cls, _lbl, _tip in NAV_ITEMS:
            self.views[key] = cls(self.stage, self)

    def select_view(self, key: str):
        for k, (btn, _lbl_key, _accent) in self.nav_buttons.items():
            if k == key:
                btn.configure(fg_color=THEME["accent_blue"], text_color="#ffffff")
            else:
                btn.configure(fg_color="transparent", text_color=THEME["text_main"])
        for v in self.views.values():
            v.grid_forget()
        view = self.views.get(key)
        if view is not None:
            view.grid(row=0, column=0, sticky="nsew")
        self.update_idletasks()

    def export_session_report(self, fmt: str):
        default_name = f"LabToolsWind_Report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.{fmt}"
        path = filedialog.asksaveasfilename(initialfile=default_name, defaultextension=f".{fmt}")
        if not path:
            return
        if fmt == "txt":
            header = f"{APP_NAME} v{APP_VERSION} — Autor: {APP_AUTHOR}\nGitHub: {GITHUB_URL}\nSocial: {SOCIAL_URL}\n{'='*60}\n"
            body = "\n".join(f"[{s}] [{mod}] {m}" for s, mod, m in self.session_entries)
            content = header + body + "\n"
        else:
            rows = "\n".join(
                f"<tr><td>{s}</td><td>{mod}</td><td>{m}</td></tr>" for s, mod, m in self.session_entries
            )
            content = (
                "<!doctype html><html><head><meta charset='utf-8'><title>LabToolsWind Report</title>"
                "<style>body{font-family:Segoe UI,sans-serif;background:#0b1120;color:#f8fafc;padding:24px}"
                "a{color:#38bdf8}table{width:100%;border-collapse:collapse}td,th{border:1px solid #334155;padding:8px;text-align:left}</style></head>"
                f"<body><h1>{APP_NAME} v{APP_VERSION}</h1><p>Autor: {APP_AUTHOR} · "
                f"<a href='{GITHUB_URL}'>{GITHUB_URL}</a> · <a href='{SOCIAL_URL}'>{SOCIAL_URL}</a></p>"
                f"<table><tr><th>Hora</th><th>Módulo</th><th>Detalle</th></tr>{rows}</table></body></html>"
            )
        Path(path).write_text(content, encoding="utf-8")
        dash = self.views.get("dashboard")
        if dash:
            dash.log(f"Reporte de sesión ({fmt.upper()}) exportado en: {path}")

    def open_help(self):
        win = ctk.CTkToplevel(self)
        win.title(t("shell.help_title", self.lang))
        win.geometry("660x410")
        txt = ctk.CTkTextbox(win, font=ctk.CTkFont(size=13))
        txt.pack(fill="both", expand=True, padx=14, pady=14)
        txt.insert("1.0", t("shell.help_body", self.lang))
        txt.configure(state="disabled")

    def set_language(self, lang: str):
        self.lang = lang
        for _key, (btn, lbl_key, _accent) in self.nav_buttons.items():
            btn.configure(text=t(lbl_key, lang))
        self.sw_dry.configure(text=t("shell.dry_run", lang))
        self.btn_help.configure(text=t("shell.help_btn", lang))
        self.lbl_status.configure(text=t("shell.ready", lang))
        self.lbl_admin.configure(text=t("shell.admin_ok" if is_admin() else "shell.admin_no", lang))
        if self.btn_uac is not None:
            self.btn_uac.configure(text=t("shell.uac_btn", lang))
        for view in self.views.values():
            view.set_language(lang)


    def _check_updates_async(self):
        def _worker():
            res = check_github_update(APP_VERSION)
            if res is not None:
                latest_tag, html_url, exe_url, exe_name = res
                self.after(0, lambda: self._notify_update(latest_tag, html_url, exe_url, exe_name))

        threading.Thread(target=_worker, daemon=True).start()

    def _notify_update(self, latest_tag: str, html_url: str, exe_url: str, exe_name: str):
        es = (self.lang == "ES")
        win = ctk.CTkToplevel(self)
        win.title("Actualización disponible" if es else "Update available")
        win.geometry("460x220")
        win.resizable(False, False)
        win.configure(fg_color=THEME["bg_sidebar"])
        win.grab_set()

        msg = (
            f"Hay una nueva versión de {APP_NAME}: {latest_tag}\n"
            f"Versión instalada: v{APP_VERSION}"
            if es else
            f"A new version of {APP_NAME} is available: {latest_tag}\n"
            f"Installed version: v{APP_VERSION}"
        )
        ctk.CTkLabel(win, text=msg, font=ctk.CTkFont(size=13, weight="bold"), text_color=THEME["text_main"], justify="center").pack(pady=(22, 8), padx=16)

        status_lbl = ctk.CTkLabel(win, text="", font=ctk.CTkFont(size=11), text_color=THEME["text_muted"])
        status_lbl.pack(pady=(0, 8))

        btn_row = ctk.CTkFrame(win, fg_color="transparent")
        btn_row.pack(pady=(4, 16))

        def _download_here():
            if not exe_url:
                webbrowser.open(html_url)
                return
            dest_name = exe_name or f"{APP_NAME}_{latest_tag}.exe"
            dest_path = Path.home() / "Downloads" / dest_name
            btn_dl.configure(state="disabled")
            status_lbl.configure(text=("Descargando..." if es else "Downloading..."), text_color=THEME["accent"])

            def _dl_worker():
                try:
                    urllib.request.urlretrieve(exe_url, str(dest_path))
                    def _ok():
                        status_lbl.configure(
                            text=(f"Guardado en Descargas: {dest_name}" if es else f"Saved to Downloads: {dest_name}"),
                            text_color=THEME["success"],
                        )
                        btn_dl.configure(
                            state="normal",
                            text=("Abrir Descargas" if es else "Open Downloads"),
                            command=lambda: os.startfile(str(dest_path.parent)) if os.name == "nt" else webbrowser.open(str(dest_path.parent)),
                        )
                    self.after(0, _ok)
                except Exception as exc:
                    self.after(0, lambda: (
                        status_lbl.configure(text=f"Error: {exc}", text_color=THEME["danger"]),
                        btn_dl.configure(state="normal"),
                    ))

            threading.Thread(target=_dl_worker, daemon=True).start()

        btn_dl = ctk.CTkButton(
            btn_row,
            text=("Descargar aquí (.exe)" if es else "Download here (.exe)"),
            fg_color=THEME["accent_blue"],
            hover_color="#1d4ed8",
            command=_download_here,
        )
        btn_dl.pack(side="left", padx=6)

        ctk.CTkButton(
            btn_row,
            text=("Abrir GitHub" if es else "Open GitHub"),
            fg_color="#334155",
            hover_color="#475569",
            command=lambda: webbrowser.open(html_url),
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btn_row,
            text=("Cerrar" if es else "Close"),
            width=76,
            fg_color="#1e293b",
            hover_color="#334155",
            command=win.destroy,
        ).pack(side="left", padx=6)


if __name__ == "__main__":
    if relaunch_as_admin():
        sys.exit(0)
    LabToolsWindApp().mainloop()
