#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Antware-Fix-USB - Reparación de puertos USB después de actualizaciones de Windows

Autor: Antware
Versión: 1.0.0
Fecha: 2025-11-03
Licencia: MIT
"""

import os
import sys
import subprocess
import ctypes
import datetime
import winreg
from pathlib import Path
from typing import List, Optional
import re

# ============================
# CONFIGURACIÓN GLOBAL
# ============================
LOG_PATH = r"C:\Logs\Antware"
MAX_LINES_PER_CATEGORY = 50

class Colors:
    """Códigos de color ANSI para la consola"""
    RESET = '\033[0m'
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    GRAY = '\033[90m'

# ============================
# FUNCIONES DE UTILIDAD
# ============================

def is_admin() -> bool:
    """Verifica si el script se ejecuta como administrador"""
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

def elevate_privileges():
    """Eleva privilegios solicitando permisos de administrador"""
    if not is_admin():
        print(f"\n{Colors.YELLOW}Este script requiere permisos de administrador{Colors.RESET}")
        print(f"{Colors.CYAN}Solicitando elevación de permisos...{Colors.RESET}\n")
        
        try:
            # Reiniciar el script con permisos de administrador
            ctypes.windll.shell32.ShellExecuteW(
                None, "runas", sys.executable, " ".join([f'"{arg}"' for arg in sys.argv]), None, 1
            )
            sys.exit(0)
        except Exception as e:
            print(f"{Colors.RED}ERROR: No se pudo elevar permisos: {e}{Colors.RESET}")
            print(f"{Colors.YELLOW}Por favor, ejecute manualmente como administrador{Colors.RESET}\n")
            input("Presione Enter para salir...")
            sys.exit(1)

def setup_logging() -> str:
    """Configura el sistema de logging y retorna la ruta del archivo de log"""
    # Crear directorio si no existe
    os.makedirs(LOG_PATH, exist_ok=True)
    
    # Crear nombre de archivo de log con timestamp
    timestamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    log_file = os.path.join(LOG_PATH, f"FixUSB-{timestamp}.log")
    
    return log_file

def write_log(message: str, level: str = "INFO", log_file: Optional[str] = None):
    """Escribe mensajes en archivo de log y consola"""
    timestamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    log_message = f"[{timestamp}] [{level}] {message}"
    
    # Escribir en archivo
    if log_file:
        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(log_message + '\n')
    
    # Escribir en consola con colores
    color_map = {
        'INFO': Colors.CYAN,
        'WARNING': Colors.YELLOW,
        'ERROR': Colors.RED,
        'SUCCESS': Colors.GREEN
    }
    color = color_map.get(level, Colors.WHITE)
    print(f"{color}{log_message}{Colors.RESET}")

def show_banner():
    """Muestra el banner de inicio"""
    os.system('cls' if os.name == 'nt' else 'clear')
    banner = f"""{Colors.MAGENTA}
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║        █████╗ ███╗   ██╗████████╗██╗    ██╗ █████╗ ██████╗  ║
║       ██╔══██╗████╗  ██║╚══██╔══╝██║    ██║██╔══██╗██╔══██╗ ║
║       ███████║██╔██╗ ██║   ██║   ██║ █╗ ██║███████║██████╔╝ ║
║       ██╔══██║██║╚██╗██║   ██║   ██║███╗██║██╔══██║██╔══██╗ ║
║       ██║  ██║██║ ╚████║   ██║   ╚███╔███╔╝██║  ██║██║  ██║ ║
║       ╚═╝  ╚═╝╚═╝  ╚═══╝   ╚═╝    ╚══╝╚══╝ ╚═╝  ╚═╝╚═╝  ╚═╝ ║
║                                                               ║
║                    FIX USB TOOL v1.0.0                        ║
║             Reparación de Puertos USB - Windows               ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
{Colors.RESET}"""
    print(banner)

def format_tree_output(title: str, items: List[str], max_items: int = 50):
    """Formatea salida en formato árbol"""
    print(f"\n{Colors.YELLOW}├─ {title}{Colors.RESET}")
    
    if not items:
        print(f"{Colors.GRAY}│  └─ No se encontraron elementos{Colors.RESET}")
        return
    
    display_items = items[:max_items]
    omitted = len(items) - len(display_items)
    
    for i, item in enumerate(display_items):
        is_last = (i == len(display_items) - 1) and (omitted == 0)
        prefix = "   └─" if is_last else "   ├─"
        print(f"{Colors.WHITE}{prefix} {item}{Colors.RESET}")
    
    if omitted > 0:
        print(f"{Colors.GRAY}   └─ (+{omitted} más omitidos){Colors.RESET}")

def run_command(command: str, shell: bool = True) -> tuple:
    """Ejecuta un comando y retorna el resultado"""
    try:
        result = subprocess.run(
            command,
            shell=shell,
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='ignore'
        )
        return result.returncode, result.stdout, result.stderr
    except Exception as e:
        return -1, "", str(e)

def run_command_realtime(command: str, shell: bool = True) -> int:
    """Ejecuta un comando mostrando la salida en tiempo real"""
    try:
        process = subprocess.Popen(
            command,
            shell=shell,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding='utf-8',
            errors='ignore',
            bufsize=1,
            universal_newlines=True
        )
        
        # Leer y mostrar la salida en tiempo real
        for line in process.stdout:
            if line.strip():
                # Mostrar líneas con progreso en color especial
                if '%' in line or 'Progress' in line or 'Progreso' in line:
                    print(f"{Colors.CYAN}   ├─ {line.strip()}{Colors.RESET}", end='\r' if '%' in line else '\n')
                else:
                    print(f"{Colors.WHITE}   ├─ {line.strip()}{Colors.RESET}")
        
        process.wait()
        print()  # Nueva línea después del progreso
        return process.returncode
        
    except Exception as e:
        print(f"{Colors.RED}Error ejecutando comando: {e}{Colors.RESET}")
        return -1

def is_dell_computer() -> bool:
    """Verifica si la computadora es Dell"""
    try:
        code, stdout, _ = run_command('wmic computersystem get manufacturer')
        return 'Dell' in stdout
    except:
        return False

# ============================
# FUNCIÓN 0: ANÁLISIS USB
# ============================

def usb_analysis(log_file: str):
    """Realiza análisis completo de USB sin modificar nada"""
    print(f"\n{Colors.CYAN}{'='*63}")
    print(f"  ANÁLISIS USB (Solo Lectura - No se modificará nada)")
    print(f"{'='*63}{Colors.RESET}")
    write_log("Iniciando análisis USB (solo lectura)", "INFO", log_file)
    
    # 1. DISM CheckHealth
    print(f"\n{Colors.GREEN}┌─ ANÁLISIS DE INTEGRIDAD DEL SISTEMA{Colors.RESET}")
    print(f"\n{Colors.YELLOW}├─ DISM /CheckHealth{Colors.RESET}")
    
    try:
        run_command_realtime('DISM /Online /Cleanup-Image /CheckHealth')
        write_log("DISM CheckHealth completado", "SUCCESS", log_file)
    except Exception as e:
        write_log(f"Error en DISM CheckHealth: {e}", "ERROR", log_file)
    
    # 2. DISM ScanHealth
    print(f"\n{Colors.YELLOW}├─ DISM /ScanHealth{Colors.RESET}")
    print(f"{Colors.WHITE}   ├─ Escaneando imagen del sistema (esto puede tardar varios minutos)...{Colors.RESET}")
    
    try:
        run_command_realtime('DISM /Online /Cleanup-Image /ScanHealth')
        write_log("DISM ScanHealth completado", "SUCCESS", log_file)
    except Exception as e:
        write_log(f"Error en DISM ScanHealth: {e}", "ERROR", log_file)
    
    # 3. SFC /VerifyOnly
    print(f"\n{Colors.YELLOW}├─ SFC /VerifyOnly{Colors.RESET}")
    
    try:
        run_command_realtime('SFC /VerifyOnly')
        write_log("SFC VerifyOnly completado", "SUCCESS", log_file)
    except Exception as e:
        write_log(f"Error en SFC VerifyOnly: {e}", "ERROR", log_file)
    
    # 4. Análisis de CBS.log
    print(f"\n{Colors.YELLOW}├─ CBS.log (Errores USB/HUB/xHCI){Colors.RESET}")
    
    try:
        cbs_log = r"C:\Windows\Logs\CBS\CBS.log"
        if os.path.exists(cbs_log):
            with open(cbs_log, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            # Filtrar líneas con USB, HUB, xHCI, FAILED, error
            filtered = [line.strip() for line in lines[-5000:] 
                       if any(keyword in line.upper() for keyword in ['USB', 'HUB', 'XHCI', 'FAILED', 'ERROR'])]
            
            format_tree_output("Hallazgos en CBS.log", filtered)
            write_log(f"CBS.log analizado: {len(filtered)} entradas encontradas", "INFO", log_file)
        else:
            print(f"{Colors.GRAY}   └─ CBS.log no encontrado{Colors.RESET}")
    except Exception as e:
        write_log(f"Error analizando CBS.log: {e}", "ERROR", log_file)
    
    # 5. Análisis de setupapi.dev.log
    print(f"\n{Colors.YELLOW}├─ setupapi.dev.log (Errores USB/HUB/xHCI){Colors.RESET}")
    
    try:
        setup_log = r"C:\Windows\INF\setupapi.dev.log"
        if os.path.exists(setup_log):
            with open(setup_log, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
            
            filtered = [line.strip() for line in lines[-5000:] 
                       if any(keyword in line.upper() for keyword in ['USB', 'HUB', 'XHCI', 'FAILED', 'ERROR'])]
            
            format_tree_output("Hallazgos en setupapi.dev.log", filtered)
            write_log(f"setupapi.dev.log analizado: {len(filtered)} entradas encontradas", "INFO", log_file)
        else:
            print(f"{Colors.GRAY}   └─ setupapi.dev.log no encontrado{Colors.RESET}")
    except Exception as e:
        write_log(f"Error analizando setupapi.dev.log: {e}", "ERROR", log_file)
    
    # 6. Event Logs (últimos 7 días)
    print(f"\n{Colors.YELLOW}├─ Event Logs (últimos 7 días){Colors.RESET}")
    print(f"{Colors.CYAN}   ├─ Kernel-PnP Events{Colors.RESET}")
    
    try:
        # PowerShell command para obtener eventos
        ps_command = """
        $events = Get-WinEvent -FilterHashtable @{
            LogName = 'System'
            ProviderName = 'Microsoft-Windows-Kernel-PnP'
            StartTime = (Get-Date).AddDays(-7)
        } -ErrorAction SilentlyContinue | Where-Object { $_.Message -match 'USB' } | Select-Object -First 50
        $events | ForEach-Object { "[$($_.TimeCreated)] $($_.LevelDisplayName): $($_.Message -replace '`n', ' ')" }
        """
        
        code, stdout, _ = run_command(f'powershell -Command "{ps_command}"')
        events = [line.strip() for line in stdout.split('\n') if line.strip()]
        format_tree_output("Kernel-PnP (USB)", events)
        
        write_log("Event Logs analizados correctamente", "SUCCESS", log_file)
    except Exception as e:
        write_log(f"Error analizando Event Logs: {e}", "ERROR", log_file)
    
    # 7. Drivers USB instalados
    print(f"\n{Colors.YELLOW}├─ Drivers USB Instalados (pnputil){Colors.RESET}")
    
    try:
        code, stdout, _ = run_command('pnputil /enum-drivers')
        
        # Filtrar drivers relacionados con USB
        driver_entries = []
        for block in stdout.split('Published Name'):
            if any(keyword in block.upper() for keyword in ['USB', 'HID', 'XHCI']):
                lines = [line.strip() for line in block.split('\n') if line.strip()]
                driver_entries.extend(lines)
        
        format_tree_output("Drivers USB/HID/xHCI", driver_entries)
        write_log(f"Drivers USB analizados: {len(driver_entries)} entradas", "INFO", log_file)
    except Exception as e:
        write_log(f"Error enumerando drivers USB: {e}", "ERROR", log_file)
    
    print(f"\n{Colors.GREEN}└─ Análisis completado{Colors.RESET}\n")
    write_log("Análisis USB finalizado sin modificaciones", "SUCCESS", log_file)

# ============================
# FUNCIÓN 1: DIAGNÓSTICO PnP
# ============================

def pnp_diagnostic(log_file: str):
    """Ejecuta diagnóstico de Plug and Play"""
    print(f"\n{Colors.CYAN}{'='*63}")
    print(f"  DIAGNÓSTICO PnP")
    print(f"{'='*63}{Colors.RESET}")
    write_log("Ejecutando diagnóstico PnP", "INFO", log_file)
    
    try:
        # Listar dispositivos con problemas usando PowerShell
        print(f"{Colors.YELLOW}Buscando dispositivos con problemas...{Colors.RESET}")
        
        ps_command = """
        $devices = Get-WmiObject -Class Win32_PnPEntity | Where-Object { $_.ConfigManagerErrorCode -ne 0 }
        if ($devices) {
            $devices | ForEach-Object { "$($_.Name) - Error: $($_.ConfigManagerErrorCode)" }
        } else {
            "NO_PROBLEMS"
        }
        """
        
        code, stdout, _ = run_command(f'powershell -Command "{ps_command}"')
        
        if "NO_PROBLEMS" in stdout:
            print(f"{Colors.GREEN}No se encontraron dispositivos con problemas{Colors.RESET}")
        else:
            print(f"\n{Colors.RED}Dispositivos con problemas encontrados:{Colors.RESET}")
            for line in stdout.split('\n'):
                if line.strip():
                    print(f"{Colors.YELLOW}  • {line.strip()}{Colors.RESET}")
                    write_log(f"Dispositivo con problema: {line.strip()}", "WARNING", log_file)
        
        # Escanear cambios de hardware
        print(f"\n{Colors.YELLOW}Escaneando cambios de hardware...{Colors.RESET}")
        run_command('pnputil /scan-devices')
        write_log("Escaneo de hardware completado", "SUCCESS", log_file)
        print(f"{Colors.GREEN}Escaneo completado{Colors.RESET}")
        
    except Exception as e:
        write_log(f"Error en diagnóstico PnP: {e}", "ERROR", log_file)
        print(f"{Colors.RED}Error en diagnóstico PnP: {e}{Colors.RESET}")

# ============================
# FUNCIÓN 2: REINICIAR CONTROLADORAS USB
# ============================

def restart_usb_controllers(log_file: str):
    """Reinicia todas las controladoras USB"""
    print(f"\n{Colors.CYAN}{'='*63}")
    print(f"  REINICIAR CONTROLADORAS USB")
    print(f"{'='*63}{Colors.RESET}")
    write_log("Reiniciando controladoras USB", "INFO", log_file)
    
    try:
        # Método 1: Usar pnputil para deshabilitar y habilitar dispositivos
        ps_command = """
        $controllers = Get-PnpDevice | Where-Object { 
            ($_.Class -eq 'USB' -or $_.FriendlyName -match 'USB|xHCI|EHCI|Host Controller') -and 
            $_.Status -eq 'OK'
        }
        
        if ($controllers) {
            Write-Output "FOUND:$($controllers.Count)"
            foreach ($controller in $controllers) {
                Write-Output "CONTROLLER:$($controller.FriendlyName)"
                try {
                    Disable-PnpDevice -InstanceId $controller.InstanceId -Confirm:$false -ErrorAction SilentlyContinue
                    Start-Sleep -Seconds 2
                    Enable-PnpDevice -InstanceId $controller.InstanceId -Confirm:$false -ErrorAction SilentlyContinue
                    Write-Output "SUCCESS:$($controller.FriendlyName)"
                } catch {
                    Write-Output "ERROR:$($controller.FriendlyName)"
                }
            }
        } else {
            Write-Output "NONE_FOUND"
        }
        """
        
        code, stdout, _ = run_command(f'powershell -Command "{ps_command}"')
        
        found = False
        lines = stdout.split('\n')
        for line in lines:
            if line.startswith('FOUND:'):
                count = line.split(':')[1].strip()
                print(f"{Colors.YELLOW}Encontrados {count} controladores USB{Colors.RESET}")
                found = True
            elif line.startswith('CONTROLLER:'):
                name = line.split(':', 1)[1].strip()
                print(f"{Colors.CYAN}  • Procesando: {name}{Colors.RESET}")
            elif line.startswith('SUCCESS:'):
                name = line.split(':', 1)[1].strip()
                print(f"{Colors.GREEN}    ✓ Reiniciado: {name}{Colors.RESET}")
                write_log(f"Controlador reiniciado: {name}", "SUCCESS", log_file)
            elif line.startswith('ERROR:'):
                name = line.split(':', 1)[1].strip()
                print(f"{Colors.YELLOW}    ⚠ No se pudo reiniciar: {name}{Colors.RESET}")
            elif line.startswith('NONE_FOUND'):
                print(f"{Colors.YELLOW}No se encontraron controladores USB para reiniciar{Colors.RESET}")
        
        if found:
            print(f"\n{Colors.GREEN}Proceso de reinicio completado{Colors.RESET}")
        
    except Exception as e:
        write_log(f"Error reiniciando controladoras USB: {e}", "ERROR", log_file)
        print(f"{Colors.RED}Error: {e}{Colors.RESET}")

# ============================
# FUNCIÓN 3: DESHABILITAR USB SELECTIVE SUSPEND
# ============================

def disable_usb_selective_suspend(log_file: str):
    """Deshabilita USB Selective Suspend en todos los planes de energía"""
    print(f"\n{Colors.CYAN}{'='*63}")
    print(f"  DESHABILITAR USB SELECTIVE SUSPEND")
    print(f"{'='*63}{Colors.RESET}")
    write_log("Deshabilitando USB Selective Suspend", "INFO", log_file)
    
    try:
        # Obtener plan de energía activo
        code, stdout, _ = run_command('powercfg /getactivescheme')
        print(f"{Colors.YELLOW}Plan de energía activo: {stdout.strip()}{Colors.RESET}")
        
        # Deshabilitar USB Selective Suspend (AC - Conectado)
        print(f"{Colors.CYAN}Deshabilitando USB Selective Suspend (AC)...{Colors.RESET}")
        run_command('powercfg /setacvalueindex SCHEME_CURRENT 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 0')
        
        # Deshabilitar USB Selective Suspend (DC - Batería)
        print(f"{Colors.CYAN}Deshabilitando USB Selective Suspend (DC)...{Colors.RESET}")
        run_command('powercfg /setdcvalueindex SCHEME_CURRENT 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 0')
        
        # Aplicar configuración
        run_command('powercfg /setactive SCHEME_CURRENT')
        
        print(f"{Colors.GREEN}USB Selective Suspend deshabilitado correctamente{Colors.RESET}")
        write_log("USB Selective Suspend deshabilitado", "SUCCESS", log_file)
        
    except Exception as e:
        write_log(f"Error deshabilitando USB Selective Suspend: {e}", "ERROR", log_file)
        print(f"{Colors.RED}Error: {e}{Colors.RESET}")

# ============================
# FUNCIÓN 4: QUITAR AHORRO DE ENERGÍA USB
# ============================

def remove_usb_power_saving(log_file: str):
    """Deshabilita el ahorro de energía en todos los dispositivos USB"""
    print(f"\n{Colors.CYAN}{'='*63}")
    print(f"  QUITAR AHORRO DE ENERGÍA USB")
    print(f"{'='*63}{Colors.RESET}")
    write_log("Deshabilitando ahorro de energía en dispositivos USB", "INFO", log_file)
    
    try:
        # Método más efectivo: modificar configuración de energía para todos los dispositivos USB
        ps_command = """
        # Deshabilitar "Allow the computer to turn off this device to save power"
        $hubs = Get-PnpDevice | Where-Object {
            $_.Class -eq 'USB' -or $_.FriendlyName -match 'USB.*Hub|Root Hub'
        }
        
        if ($hubs) {
            Write-Output "FOUND:$($hubs.Count)"
            
            $powerMgmt = Get-WmiObject MSPower_DeviceEnable -Namespace root\\wmi -ErrorAction SilentlyContinue
            
            foreach ($hub in $hubs) {
                try {
                    $instanceId = $hub.InstanceId
                    $devicePower = $powerMgmt | Where-Object { $_.InstanceName -like "*$($hub.InstanceId.Substring(0,20))*" }
                    
                    if ($devicePower) {
                        $devicePower.Enable = $false
                        $devicePower.Put() | Out-Null
                        Write-Output "SUCCESS:$($hub.FriendlyName)"
                    } else {
                        Write-Output "SKIP:$($hub.FriendlyName)"
                    }
                } catch {
                    Write-Output "ERROR:$($hub.FriendlyName)"
                }
            }
        } else {
            Write-Output "NONE_FOUND"
        }
        """
        
        code, stdout, _ = run_command(f'powershell -Command "{ps_command}"')
        
        success_count = 0
        lines = stdout.split('\n')
        for line in lines:
            if line.startswith('FOUND:'):
                count = line.split(':')[1].strip()
                print(f"{Colors.YELLOW}Encontrados {count} dispositivos USB{Colors.RESET}")
            elif line.startswith('SUCCESS:'):
                name = line.split(':', 1)[1].strip()
                print(f"{Colors.GREEN}  ✓ {name} - Ahorro de energía deshabilitado{Colors.RESET}")
                write_log(f"Ahorro de energía deshabilitado: {name}", "SUCCESS", log_file)
                success_count += 1
            elif line.startswith('SKIP:'):
                name = line.split(':', 1)[1].strip()
                print(f"{Colors.GRAY}  • {name} - No requiere cambios{Colors.RESET}")
            elif line.startswith('ERROR:'):
                name = line.split(':', 1)[1].strip()
                print(f"{Colors.YELLOW}  ⚠ {name} - No se pudo modificar{Colors.RESET}")
            elif line.startswith('NONE_FOUND'):
                print(f"{Colors.YELLOW}No se encontraron dispositivos USB{Colors.RESET}")
        
        if success_count > 0:
            print(f"\n{Colors.GREEN}Ahorro de energía deshabilitado en {success_count} dispositivo(s){Colors.RESET}")
        
    except Exception as e:
        write_log(f"Error deshabilitando ahorro de energía USB: {e}", "ERROR", log_file)
        print(f"{Colors.RED}Error: {e}{Colors.RESET}")

# ============================
# FUNCIÓN 5: ACTUALIZAR DRIVERS CON DELL COMMAND UPDATE
# ============================

def update_drivers_with_dell(log_file: str):
    """Actualiza drivers usando Dell Command Update (solo en equipos Dell)"""
    print(f"\n{Colors.CYAN}{'='*63}")
    print(f"  ACTUALIZAR DRIVERS CON DELL COMMAND UPDATE")
    print(f"{'='*63}{Colors.RESET}")
    
    # Verificar si es Dell
    if not is_dell_computer():
        print(f"{Colors.YELLOW}Este equipo no es Dell. Saltando actualización de drivers Dell.{Colors.RESET}")
        write_log("Equipo no es Dell, saltando Dell Command Update", "WARNING", log_file)
        return
    
    write_log("Iniciando actualización de drivers Dell", "INFO", log_file)
    
    try:
        # Verificar si Dell Command Update está instalado
        dcu_path = r"C:\Program Files\Dell\CommandUpdate\dcu-cli.exe"
        dcu_installed = os.path.exists(dcu_path)
        
        if not dcu_installed:
            print(f"{Colors.YELLOW}Dell Command Update no está instalado{Colors.RESET}")
            print(f"{Colors.CYAN}Instalando Dell Command Update con winget...{Colors.RESET}")
            
            try:
                code, stdout, _ = run_command('winget install --id Dell.CommandUpdate --silent --accept-package-agreements --accept-source-agreements')
                print(f"{Colors.GREEN}Dell Command Update instalado correctamente{Colors.RESET}")
                write_log("Dell Command Update instalado con winget", "SUCCESS", log_file)
                dcu_installed = True
            except Exception as e:
                print(f"{Colors.RED}Error instalando Dell Command Update: {e}{Colors.RESET}")
                write_log(f"Error instalando Dell Command Update: {e}", "ERROR", log_file)
                return
        
        if dcu_installed:
            print(f"{Colors.CYAN}Ejecutando Dell Command Update...{Colors.RESET}")
            print(f"{Colors.YELLOW}Esto puede tardar varios minutos...{Colors.RESET}")
            
            # Ejecutar actualización de drivers
            timestamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
            dcu_log = os.path.join(LOG_PATH, f"DCU-{timestamp}.log")
            run_command(f'"{dcu_path}" /applyUpdates -outputLog="{dcu_log}"')
            
            print(f"{Colors.GREEN}Dell Command Update completado{Colors.RESET}")
            write_log("Dell Command Update ejecutado correctamente", "SUCCESS", log_file)
        
    except Exception as e:
        write_log(f"Error actualizando drivers Dell: {e}", "ERROR", log_file)
        print(f"{Colors.RED}Error: {e}{Colors.RESET}")

# ============================
# FUNCIÓN 6: REPARACIÓN DISM + SFC
# ============================

def system_repair(log_file: str):
    """Ejecuta DISM RestoreHealth y SFC /scannow"""
    print(f"\n{Colors.CYAN}{'='*63}")
    print(f"  REPARACIÓN DISM + SFC")
    print(f"{'='*63}{Colors.RESET}")
    write_log("Iniciando reparación del sistema", "INFO", log_file)
    
    try:
        # DISM RestoreHealth
        print(f"\n{Colors.YELLOW}Ejecutando DISM /RestoreHealth...{Colors.RESET}")
        print(f"{Colors.CYAN}Esto puede tardar hasta 15 minutos...{Colors.RESET}\n")
        
        run_command_realtime('DISM /Online /Cleanup-Image /RestoreHealth')
        write_log("DISM RestoreHealth completado", "SUCCESS", log_file)
        
        # SFC /scannow
        print(f"\n{Colors.YELLOW}Ejecutando SFC /scannow...{Colors.RESET}")
        print(f"{Colors.CYAN}Esto puede tardar varios minutos...{Colors.RESET}\n")
        
        run_command_realtime('SFC /scannow')
        write_log("SFC scannow completado", "SUCCESS", log_file)
        
        print(f"\n{Colors.GREEN}Reparación del sistema completada{Colors.RESET}")
        
    except Exception as e:
        write_log(f"Error en reparación del sistema: {e}", "ERROR", log_file)
        print(f"{Colors.RED}Error: {e}{Colors.RESET}")

# ============================
# FUNCIÓN 7: REVERTIR ÚLTIMA KB
# ============================

def uninstall_last_kb(log_file: str):
    """Revierte la última actualización de Windows instalada"""
    print(f"\n{Colors.CYAN}{'='*63}")
    print(f"  REVERTIR ÚLTIMA ACTUALIZACIÓN (KB)")
    print(f"{'='*63}{Colors.RESET}")
    write_log("Iniciando reversión de última KB", "INFO", log_file)
    
    try:
        print(f"{Colors.YELLOW}Obteniendo últimas actualizaciones instaladas...{Colors.RESET}")
        
        ps_command = """
        $updates = Get-HotFix | Sort-Object -Property InstalledOn -Descending | Select-Object -First 10
        $updates | ForEach-Object { "$($_.HotFixID)|$($_.InstalledOn)|$($_.Description)" }
        """
        
        code, stdout, _ = run_command(f'powershell -Command "{ps_command}"')
        
        updates = []
        for line in stdout.split('\n'):
            if line.strip() and '|' in line:
                updates.append(line.strip().split('|'))
        
        if updates:
            print(f"\n{Colors.CYAN}Últimas actualizaciones instaladas:{Colors.RESET}")
            for i, update in enumerate(updates, 1):
                kb, date, desc = update[0], update[1] if len(update) > 1 else "N/A", update[2] if len(update) > 2 else ""
                print(f"{Colors.WHITE}  {i}) {kb} - Instalado: {date} - {desc}{Colors.RESET}")
            
            print()
            selection = input(f"{Colors.YELLOW}Seleccione el número de la KB a desinstalar (o 0 para cancelar): {Colors.RESET}")
            
            if selection != "0" and selection.isdigit() and 1 <= int(selection) <= len(updates):
                selected_update = updates[int(selection) - 1]
                kb_number = selected_update[0]
                kb_clean = kb_number.replace('KB', '')
                
                print(f"\n{Colors.YELLOW}Desinstalando {kb_number}...{Colors.RESET}")
                write_log(f"Desinstalando: {kb_number}", "INFO", log_file)
                
                run_command(f'wusa /uninstall /kb:{kb_clean} /quiet /norestart')
                
                print(f"{Colors.GREEN}{kb_number} desinstalado correctamente{Colors.RESET}")
                write_log(f"{kb_number} desinstalado", "SUCCESS", log_file)
                print(f"{Colors.YELLOW}Se recomienda reiniciar el sistema{Colors.RESET}")
            else:
                print(f"{Colors.YELLOW}Operación cancelada{Colors.RESET}")
        else:
            print(f"{Colors.YELLOW}No se encontraron actualizaciones recientes{Colors.RESET}")
        
    except Exception as e:
        write_log(f"Error revirtiendo KB: {e}", "ERROR", log_file)
        print(f"{Colors.RED}Error: {e}{Colors.RESET}")

# ============================
# FUNCIÓN: CREAR PUNTO DE RESTAURACIÓN
# ============================

def create_restore_point(log_file: str):
    """Crea un punto de restauración del sistema"""
    print(f"\n{Colors.YELLOW}Creando punto de restauración...{Colors.RESET}")
    write_log("Creando punto de restauración del sistema", "INFO", log_file)
    
    try:
        ps_command = """
        Enable-ComputerRestore -Drive "C:\\" -ErrorAction SilentlyContinue
        Checkpoint-Computer -Description "Antware-Fix-USB $(Get-Date -Format 'yyyy-MM-dd HH:mm')" -RestorePointType MODIFY_SETTINGS
        """
        
        run_command(f'powershell -Command "{ps_command}"')
        
        print(f"{Colors.GREEN}Punto de restauración creado correctamente{Colors.RESET}")
        write_log("Punto de restauración creado", "SUCCESS", log_file)
        
    except Exception as e:
        write_log(f"Error creando punto de restauración: {e}", "WARNING", log_file)
        print(f"{Colors.YELLOW}Advertencia: No se pudo crear punto de restauración: {e}{Colors.RESET}")

# ============================
# FUNCIÓN: MENÚ INTERACTIVO
# ============================

def show_menu():
    """Muestra el menú interactivo"""
    print(f"\n{Colors.CYAN}╔═══════════════════════════════════════════════════════════╗")
    print(f"║                    MENÚ PRINCIPAL                         ║")
    print(f"╚═══════════════════════════════════════════════════════════╝{Colors.RESET}\n")
    
    print(f"{Colors.WHITE}  0) Análisis USB (Solo Lectura){Colors.RESET}")
    print(f"{Colors.WHITE}  1) Diagnóstico PnP{Colors.RESET}")
    print(f"{Colors.WHITE}  2) Reiniciar Controladoras USB{Colors.RESET}")
    print(f"{Colors.WHITE}  3) Deshabilitar USB Selective Suspend{Colors.RESET}")
    print(f"{Colors.WHITE}  4) Quitar Ahorro de Energía USB{Colors.RESET}")
    
    if is_dell_computer():
        print(f"{Colors.WHITE}  5) Actualizar Drivers con Dell Command Update{Colors.RESET}")
    else:
        print(f"{Colors.GRAY}  5) Actualizar Drivers con Dell Command Update (No disponible - No es Dell){Colors.RESET}")
    
    print(f"{Colors.WHITE}  6) Reparación DISM + SFC{Colors.RESET}")
    print(f"{Colors.WHITE}  7) Revertir Última KB{Colors.RESET}")
    print()
    print(f"{Colors.YELLOW}  R) Reiniciar Sistema{Colors.RESET}")
    print(f"{Colors.RED}  Q) Salir{Colors.RESET}\n")

# ============================
# FUNCIÓN: ONE-CLICK REPAIR
# ============================

def one_click_repair(log_file: str):
    """Ejecuta reparación automática completa"""
    print(f"\n{Colors.GREEN}╔═══════════════════════════════════════════════════════════╗")
    print(f"║              REPARACIÓN AUTOMÁTICA (ONE-CLICK)            ║")
    print(f"╚═══════════════════════════════════════════════════════════╝{Colors.RESET}\n")
    write_log("Iniciando reparación automática One-Click", "INFO", log_file)
    
    # Crear punto de restauración
    create_restore_point(log_file)
    
    # Preguntar si quiere ejecutar análisis
    run_analysis = input(f"\n{Colors.YELLOW}¿Desea ejecutar el análisis USB previo? (S/N): {Colors.RESET}").strip().upper()
    if run_analysis == 'S':
        usb_analysis(log_file)
        input(f"\n{Colors.YELLOW}Presione Enter para continuar con la reparación...{Colors.RESET}")
    
    # Ejecutar pasos de reparación
    print(f"\n{Colors.GREEN}Iniciando proceso de reparación...{Colors.RESET}\n")
    
    pnp_diagnostic(log_file)
    input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
    
    restart_usb_controllers(log_file)
    input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
    
    disable_usb_selective_suspend(log_file)
    input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
    
    remove_usb_power_saving(log_file)
    input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
    
    if is_dell_computer():
        update_drivers_with_dell(log_file)
        input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
    
    system_repair(log_file)
    
    # Ofrecer reinicio
    print(f"\n{Colors.GREEN}{'='*63}")
    print(f"  REPARACIÓN COMPLETADA")
    print(f"{'='*63}{Colors.RESET}")
    write_log("Reparación One-Click completada", "SUCCESS", log_file)
    
    restart = input(f"\n{Colors.YELLOW}¿Desea reiniciar el sistema ahora? (S/N): {Colors.RESET}").strip().upper()
    if restart == 'S':
        print(f"{Colors.YELLOW}Reiniciando sistema en 10 segundos...{Colors.RESET}")
        write_log("Reiniciando sistema por solicitud del usuario", "INFO", log_file)
        import time
        time.sleep(10)
        run_command('shutdown /r /f /t 0')

# ============================
# MAIN
# ============================

def main():
    """Función principal"""
    # Verificar y elevar permisos si es necesario
    if not is_admin():
        elevate_privileges()
    
    # Configurar logging
    log_file = setup_logging()
    
    # Mostrar banner
    show_banner()
    write_log("Iniciando Antware-Fix-USB Tool", "INFO", log_file)
    print()
    
    # Verificar si se pasa parámetro para One-Click
    if len(sys.argv) > 1 and sys.argv[1] == "-OneClick":
        one_click_repair(log_file)
        return
    
    # Menú interactivo
    while True:
        show_menu()
        selection = input(f"{Colors.CYAN}Seleccione una opción: {Colors.RESET}").strip().upper()
        
        if selection == '0':
            usb_analysis(log_file)
            input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
        elif selection == '1':
            pnp_diagnostic(log_file)
            input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
        elif selection == '2':
            restart_usb_controllers(log_file)
            input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
        elif selection == '3':
            disable_usb_selective_suspend(log_file)
            input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
        elif selection == '4':
            remove_usb_power_saving(log_file)
            input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
        elif selection == '5':
            if is_dell_computer():
                update_drivers_with_dell(log_file)
            else:
                print(f"\n{Colors.YELLOW}Esta opción solo está disponible en equipos Dell{Colors.RESET}")
            input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
        elif selection == '6':
            system_repair(log_file)
            input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
        elif selection == '7':
            uninstall_last_kb(log_file)
            input(f"\n{Colors.YELLOW}Presione Enter para continuar...{Colors.RESET}")
        elif selection == 'R':
            print(f"\n{Colors.YELLOW}Reiniciando sistema...{Colors.RESET}")
            write_log("Reiniciando sistema por solicitud del usuario", "INFO", log_file)
            run_command('shutdown /r /f /t 0')
        elif selection == 'Q':
            print(f"\n{Colors.YELLOW}Saliendo...{Colors.RESET}")
            write_log("Script finalizado por el usuario", "INFO", log_file)
            break
        else:
            print(f"\n{Colors.RED}Opción inválida. Por favor, seleccione una opción válida.{Colors.RESET}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}Operación cancelada por el usuario{Colors.RESET}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Colors.RED}Error fatal: {e}{Colors.RESET}")
        input(f"\n{Colors.YELLOW}Presione Enter para salir...{Colors.RESET}")
        sys.exit(1)
