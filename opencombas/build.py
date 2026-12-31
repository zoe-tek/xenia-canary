"""Build a fresh Windows x64 portable test folder beside the source tree."""
from pathlib import Path
import platform
import subprocess
from package import package
import sys

root = Path(__file__).resolve().parents[1]
out = root.parent / 'OpenCombas-v15-dev'
if sys.platform != 'win32' or platform.machine().lower() not in ('amd64', 'x86_64'):
    sys.exit('Requires a Windows x64 build host. See opencombas/README.md.')
if out.exists():
    sys.exit(f'Preserving existing directory {out}. Choose a new build location.')
subprocess.run([sys.executable, 'xenia-build.py', 'build', '--config=Release',
                '--target=xenia-app'], cwd=root, check=True)
exe = root / 'build/bin/Windows/Release/xenia_canary_netplay.exe'
if not exe.is_file() or exe.stat().st_size < 100000:
    sys.exit(f'Missing build output {exe}')
package(exe, out)
