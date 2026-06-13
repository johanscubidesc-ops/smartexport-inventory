#!/usr/bin/env python3
# =============================================================================
# SmartExport Inventory — install.py
# Script de instalación y configuración automática del proyecto
# =============================================================================

import subprocess
import sys
import os
import json

def imprimir_banner():
    """Muestra el banner de bienvenida."""
    print("""
╔══════════════════════════════════════════════════════════╗
║        SmartExport Inventory — Instalador               ║
║        Frunacol Exportaciones S.A.                      ║
║        Universidad ECCI — Proyecto Académico            ║
╚══════════════════════════════════════════════════════════╝
    """)

def verificar_python():
    """Verifica la versión de Python instalada."""
    version = sys.version_info
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detectado")
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Se requiere Python 3.8 o superior")
        sys.exit(1)

def instalar_dependencias():
    """Instala las dependencias del requirements.txt."""
    print("\n📦 Instalando dependencias...")
    try:
        subprocess.check_call([
            sys.executable, "-m", "pip", "install",
            "-r", "requirements.txt", "--quiet"
        ])
        print("✅ Dependencias instaladas correctamente")
    except subprocess.CalledProcessError:
        print("❌ Error instalando dependencias")
        sys.exit(1)

def crear_env():
    """Crea el archivo .env con configuración base."""
    env_path = ".env"
    if not os.path.exists(env_path):
        contenido_env = """# ==============================================
# SmartExport Inventory — Variables de Entorno
# ==============================================

# Clave secreta de Flask (cambiar en producción)
SECRET_KEY=smartexport-frunacol-2024-secretkey

# Ruta al archivo JSON de credenciales de Firebase
# Descarga desde: Firebase Console > Configuración > Cuentas de servicio
FIREBASE_CREDENTIALS=firebase-credentials.json

# Entorno de ejecución
FLASK_ENV=development
FLASK_DEBUG=True
"""
        with open(env_path, 'w', encoding='utf-8') as f:
            f.write(contenido_env)
        print("✅ Archivo .env creado")
    else:
        print("ℹ️  Archivo .env ya existe, no se sobreescribe")

def crear_firebase_placeholder():
    """Crea un placeholder del archivo de credenciales Firebase."""
    firebase_path = "firebase-credentials.json"
    if not os.path.exists(firebase_path):
        placeholder = {
            "_instrucciones": [
                "1. Ve a Firebase Console: https://console.firebase.google.com",
                "2. Selecciona tu proyecto (o crea uno nuevo)",
                "3. Ve a Configuración del proyecto > Cuentas de servicio",
                "4. Haz clic en 'Generar nueva clave privada'",
                "5. Descarga el JSON y reemplaza este archivo con el contenido descargado"
            ],
            "type": "service_account",
            "project_id": "TU-PROJECT-ID-AQUI",
            "private_key_id": "REEMPLAZAR",
            "private_key": "REEMPLAZAR",
            "client_email": "REEMPLAZAR",
            "client_id": "REEMPLAZAR",
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token"
        }
        with open(firebase_path, 'w', encoding='utf-8') as f:
            json.dump(placeholder, f, indent=2, ensure_ascii=False)
        print("✅ Placeholder firebase-credentials.json creado")
        print("   ⚠️  IMPORTANTE: Reemplaza con tus credenciales reales de Firebase")
    else:
        print("ℹ️  firebase-credentials.json ya existe")

def mostrar_instrucciones_finales():
    """Muestra instrucciones para ejecutar el proyecto."""
    print("""
╔══════════════════════════════════════════════════════════╗
║              ✅ INSTALACIÓN COMPLETA                    ║
╚══════════════════════════════════════════════════════════╝

📋 PASOS PARA EJECUTAR EL SISTEMA:

  1. (Opcional) Configura Firebase:
     → Edita firebase-credentials.json con tus credenciales reales
     → O ejecuta en MODO DEMO (sin Firebase) directamente

  2. Ejecuta el servidor:
     → En la carpeta del proyecto:
        python backend/app.py

  3. Abre en el navegador:
     → http://localhost:5000

📂 ESTRUCTURA DEL PROYECTO:
  smartexport/
  ├── backend/
  │   └── app.py              ← Servidor Flask principal
  ├── frontend/
  │   ├── templates/
  │   │   └── index.html      ← Interfaz web
  │   └── static/
  │       ├── css/main.css    ← Estilos
  │       └── js/main.js      ← Lógica frontend
  ├── docs/                   ← Documentación
  ├── tests/                  ← Pruebas unitarias
  ├── requirements.txt        ← Dependencias Python
  ├── install.py              ← Este script
  └── .env                    ← Variables de entorno

🔧 TECNOLOGÍAS UTILIZADAS:
  • Python 3.8+  + Flask 3.0
  • Firebase Admin SDK + Firestore
  • HTML5 + CSS3 + JavaScript ES6+
  • ReportLab (PDF) + OpenPyXL (Excel)

👥 EQUIPO DE DESARROLLO — Universidad ECCI:
  • Johan Santiago Cubides Castillo
  • Juan David Davila Vargas
  • Cesar David Camacho Molina
  • Juan David Monroy Perez
  • Nicol Dayana Siabato Salinas
    """)

if __name__ == '__main__':
    imprimir_banner()
    verificar_python()
    instalar_dependencias()
    crear_env()
    crear_firebase_placeholder()
    mostrar_instrucciones_finales()
