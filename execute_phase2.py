#!/usr/bin/env python3
"""
Script wrapper para ejecutar run_pipeline.py sin dependencias de venv
"""

import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent

# Cambiar al directorio del proyecto
import os
os.chdir(PROJECT_ROOT)

# Ejecutar el pipeline
try:
    result = subprocess.run(
        [sys.executable, "scripts/run_pipeline.py"],
        cwd=str(PROJECT_ROOT),
    )
    sys.exit(result.returncode)
except Exception as e:
    print(f"❌ Error ejecutando pipeline: {e}")
    sys.exit(1)
