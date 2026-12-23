"""Launch the packaged app without source files or Python on PATH."""
import os, tempfile, subprocess, shutil
from pathlib import Path
with tempfile.TemporaryDirectory() as folder:
    exe = shutil.copy2(Path(__file__).resolve().parents[1]/"dist"/"DesktopWombat.exe", folder)
    env = dict(os.environ, PATH=os.environ["SystemRoot"] + r"\System32", LOCALAPPDATA=folder)
    for key in ("PYTHONPATH","PYTHONHOME"):
        env.pop(key,None)
    subprocess.run([exe,"--smoke-test"], cwd=folder, env=env, check=True, timeout=60)
    print("Standalone startup passed")
