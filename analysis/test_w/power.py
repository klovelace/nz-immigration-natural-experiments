"""Runs `models.py power` (replicate.py passes no arguments)."""
import pathlib, subprocess, sys
sys.exit(subprocess.call([sys.executable, str(pathlib.Path(__file__).with_name("models.py")), "power"]))
