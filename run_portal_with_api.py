#!/usr/bin/env python
"""
Script para iniciar el portal con API key desde .env
USO: python run_portal_with_api.py
"""
import os
import subprocess
import sys
from pathlib import Path

# Cargar .env
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("⚠️ python-dotenv no instalado. Instalando...")
    subprocess.run([sys.executable, "-m", "pip", "install", "python-dotenv", "-q"])
    from dotenv import load_dotenv
    load_dotenv()

# Verificar que .env existe
if not Path(".env").exists():
    print("❌ ERROR: Archivo .env no encontrado")
    print("Crea .env con OPENAI_API_KEY y OPENAI_MODEL")
    sys.exit(1)

# Variables del .env
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-4o-mini')

if not OPENAI_API_KEY:
    print("❌ ERROR: OPENAI_API_KEY no configurada en .env")
    sys.exit(1)

# Configurar variables de entorno
os.environ['OPENAI_API_KEY'] = OPENAI_API_KEY
os.environ['OPENAI_MODEL'] = OPENAI_MODEL

print("=" * 80)
print("PORTAL DE BECAS RD")
print("=" * 80)
print(f"✅ OpenAI: {OPENAI_MODEL}")
print(f"✅ Acceso: http://localhost:8000")
print("✅ Configuración cargada desde .env\n")
print("Iniciando servidor...\n")

# Ejecutar servidor
subprocess.run([sys.executable, "scripts/serve_portal.py"])
