# 🔧 Antware-Fix-USB

![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)
![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)
![Platform](https://img.shields.io/badge/platform-Windows-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

> **Herramienta profesional para diagnosticar y reparar problemas de puertos USB en Windows**

Solución completa para problemas de USB después de actualizaciones de Windows. Incluye análisis detallado, reparación automática y modo interactivo.

---

## ⚡ Inicio Rápido

```bash
# Clonar repositorio
git clone https://github.com/antware/fix-usb
cd fix-usb

# Ejecutar (auto-eleva permisos)
python fix_usb_antware.py
```

O simplemente ejecuta: **`RUN.bat`** ⚡

---

## ✨ Características Principales

| Función | Descripción | Sin Modificaciones |
|---------|-------------|-------------------|
| 🔍 **Análisis USB** | Diagnóstico completo del sistema | ✅ Solo lectura |
| 🔧 **Diagnóstico PnP** | Detecta dispositivos con problemas | ❌ Escanea |
| 🔄 **Reinicio Controladoras** | Reinicia todos los controladores USB | ❌ Modifica |
| ⚡ **USB Suspend** | Deshabilita suspensión selectiva | ❌ Modifica |
| 💾 **Ahorro Energía** | Elimina ahorro de energía en USB | ❌ Modifica |
| 🖥️ **Dell Drivers** | Actualiza drivers (solo Dell) | ❌ Modifica |
| 🛠️ **DISM + SFC** | Repara integridad del sistema | ❌ Modifica |
| ⏪ **Revertir KB** | Desinstala actualizaciones | ❌ Modifica |

### 🎯 Modo One-Click
```bash
python fix_usb_antware.py -OneClick
```
Ejecuta todas las reparaciones automáticamente con un solo comando.

---

## 📋 Requisitos

- ✅ **Sistema Operativo**: Windows 10/11 (64-bit)
- ✅ **Python**: 3.7 o superior
- ✅ **Dependencias**: Ninguna (solo librerías estándar)
- ✅ **Permisos**: Administrador (solicita automáticamente)
- ⚠️ **Internet**: Recomendado (para opciones 5 y 6)

---

## 📁 Estructura del Proyecto

```
Antware-Fix-USB/
├── 🐍 fix_usb_antware.py    # Script principal Python (835 líneas)
├── ⚡ RUN.bat                # Launcher Windows (doble clic para ejecutar)
├── 📖 README.md              # Este archivo - Documentación completa
├── 📋 VERIFICACION.md        # Documentación técnica y pruebas
└── 📄 LICENSE                # Licencia MIT
```

## � Uso del Menú Interactivo

```
╔═══════════════════════════════════════════════════════════╗
║        █████╗ ███╗   ██╗████████╗██╗    ██╗ █████╗ ██████╗  ║
║                    FIX USB TOOL v1.0.0                        ║
╚═══════════════════════════════════════════════════════════╝

╔═══════════════════════════════════════════════════════════╗
║                    MENÚ PRINCIPAL                         ║
╚═══════════════════════════════════════════════════════════╝

  0) Análisis USB (Solo Lectura)
  1) Diagnóstico PnP
  2) Reiniciar Controladoras USB
  3) Deshabilitar USB Selective Suspend
  4) Quitar Ahorro de Energía USB
  5) Actualizar Drivers con Dell Command Update
  6) Reparación DISM + SFC
  7) Revertir Última KB

  R) Reiniciar Sistema
  Q) Salir
```

**Recomendación**: Empieza siempre con la **Opción 0** para análisis sin modificar nada.

---

## 🔍 Análisis USB (Opción 0)

**Diagnóstico completo sin modificar nada del sistema:**

- ✅ DISM /CheckHealth y /ScanHealth (con progreso en tiempo real)
- ✅ SFC /VerifyOnly (verificación de integridad)
- ✅ Análisis de CBS.log y setupapi.dev.log
- ✅ Event Logs de los últimos 7 días (Kernel-PnP, USBXHCI, DriverFrameworks)
- ✅ Drivers USB instalados (pnputil)

**Formato de salida en árbol con límite de 50 líneas por categoría.**

### Ejemplo de Salida:

```
┌─ ANÁLISIS DE INTEGRIDAD DEL SISTEMA

├─ DISM /ScanHealth
   ├─ [==========================100.0%==========================]
   └─ The operation completed successfully.

├─ Hallazgos en CBS.log
   ├─ 2025-11-03 10:15:23, Info [SR] Verifying USB drivers
   ├─ 2025-11-03 10:15:24, Info USB\ROOT_HUB30 [OK]
   └─ (+12 más omitidos)

├─ Drivers USB/HID/xHCI
   ├─ usbxhci.inf - Microsoft - v10.0.19041.1288
   ├─ usbhub3.inf - Microsoft - v10.0.19041.1288
   └─ (+25 más omitidos)
```

---

## 📊 Sistema de Logs

**Ubicación**: `C:\Logs\Antware\FixUSB-YYYYMMDD-HHMMSS.log`

```log
[2025-11-03 10:15:23] [INFO] Iniciando Antware-Fix-USB Tool
[2025-11-03 10:15:25] [SUCCESS] DISM CheckHealth completado
[2025-11-03 10:15:30] [WARNING] Dispositivo con problema detectado
[2025-11-03 10:15:35] [ERROR] Error en operación específica
```

**Características**:
- ✅ Logs con timestamp automático
- ✅ Niveles: INFO, SUCCESS, WARNING, ERROR
- ✅ Salida simultánea en archivo y consola con colores
- ✅ Se crea automáticamente el directorio si no existe

---

## �️ Seguridad y Backups

- ✅ **Auto-elevación de permisos**: Solicita UAC automáticamente
- ✅ **Punto de restauración**: Se crea antes de modificaciones importantes
- ✅ **Logs detallados**: Registro completo de todas las acciones
- ✅ **Modo análisis**: Opción 0 no modifica nada del sistema
- ✅ **Manejo de errores**: Continúa funcionando aunque falle una operación

---

## ⏱️ Tiempo de Ejecución Estimado

| Opción | Función | Tiempo Estimado |
|--------|---------|-----------------|
| 0 | Análisis USB | 5-10 minutos |
| 1 | Diagnóstico PnP | < 1 minuto |
| 2 | Reiniciar Controladoras | 30 seg - 2 min |
| 3 | USB Selective Suspend | < 10 segundos |
| 4 | Ahorro de Energía | 30 seg - 1 min |
| 5 | Dell Command Update | 5-20 minutos |
| 6 | DISM + SFC | 15-30 minutos |
| 7 | Revertir KB | < 1 minuto |

---

## 🐛 Solución de Problemas

| Problema | Solución |
|----------|----------|
| Script no inicia | Verifica Python instalado: `python --version` |
| UAC no aparece | Busca ventana minimizada o en barra de tareas |
| Opción 5 no disponible | Solo funciona en equipos Dell |
| DISM/SFC muy lento | Es normal, puede tardar 15-30 minutos |
| Error de permisos | Ejecuta como administrador manualmente |

---

## 📝 Notas Importantes

- ⚠️ **Conexión a Internet**: Recomendada para opciones 5 y 6
- ⚠️ **Tiempo de ejecución**: DISM puede tardar más de 15 minutos
- ⚠️ **Punto de restauración**: Se crea automáticamente antes de cambios
- ⚠️ **Reinicio**: Algunas opciones requieren reiniciar Windows
- ℹ️ **Compatibilidad**: Solo Windows 10/11 (64-bit)

---

## 📄 Licencia

**MIT License** - Ver [LICENSE](LICENSE) para más detalles.

---

## 👤 Autor

**Antware** - Desarrollador de soluciones para Windows

---

## 🤝 Contribuir

¿Quieres mejorar este proyecto?

1. Fork el repositorio
2. Crea tu rama: `git checkout -b feature/nueva-funcion`
3. Commit: `git commit -m 'Agregar nueva función'`
4. Push: `git push origin feature/nueva-funcion`
5. Abre un Pull Request

---

## � Soporte

**¿Necesitas ayuda?**

1. 📋 Revisa los logs: `C:\Logs\Antware`
2. 📖 Lee el archivo: `VERIFICACION.md`
3. 🐛 Abre un issue en GitHub
4. � Incluye el log relevante

---

## 🙏 Agradecimientos

- Microsoft Documentation
- Dell Command Update Team
- Comunidad de Python y PowerShell

---

<div align="center">

**⚡ Desarrollado con ❤️ por Antware**

*Última actualización: 3 de noviembre de 2025*

[![Python](https://img.shields.io/badge/Made%20with-Python-blue?logo=python)](https://www.python.org/)
[![Windows](https://img.shields.io/badge/Platform-Windows-blue?logo=windows)](https://www.microsoft.com/windows)

</div>
