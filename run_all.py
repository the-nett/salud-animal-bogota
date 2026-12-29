"""Ejecuta todo el proceso en orden: 6 dimensiones, 2 tablas de hechos y la validación."""
import subprocess
import sys
from pathlib import Path

carpeta = Path(__file__).resolve().parent / "scripts"
for script in sorted(carpeta.glob("[0-9]_*.py")):
    print(f"\n>>> {script.name}")
    subprocess.run([sys.executable, str(script)], check=True)
