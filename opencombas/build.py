"""Build a fresh Windows x64 portable test folder beside the source tree."""
from pathlib import Path
import platform
import subprocess
import shutil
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
out.mkdir()
shutil.copy2(exe, out / exe.name)
for dll in exe.parent.glob('*.dll'):
    shutil.copy2(dll, out / dll.name)
shutil.copy2(root / 'LICENSE', out / 'LICENSE')
shutil.copy2(root / 'opencombas/portable.toml', out / 'xenia-canary-netplay.config.toml')
(out / 'portable.txt').touch()
for name, mode in [('Offline', 0), ('Multiplayer', 2)]:
    (out / f'{name}.cmd').write_text(
        '@echo off\ncd /d "%~dp0"\n'
        f'"%~dp0{exe.name}" --network_mode={mode} %*\n', encoding='ascii')
print(out)
