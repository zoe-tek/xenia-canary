"""Stage a fresh Graphics6 client from explicit inputs, never a used install."""
from pathlib import Path
import shutil
import sys
import zipfile

here = Path(__file__).resolve().parent
templates = here / "portable"
# Use the same patch as the OpenCombas release workflow. Preserve the two
# spaces in the upstream filename and never take files from a played copy.
patch = here.parent / "resources" / "patches" / "534507D4  - Chromehounds.patch.toml"
launchers = (
    "Play.sh", "Multiplayer.sh", "Presets.sh", "SelectPreset.sh",
    "Offline.cmd", "Multiplayer.cmd", "SelectPreset.cmd",
    "Cache.txt", "Preset.txt", "README.txt",
    "xenia/xenia-canary-netplay.config.toml",
)


def package(exe, dest):
    if exe.name != "xenia_canary_netplay.exe" or not exe.is_file():
        raise SystemExit(f"Missing built emulator at {exe}")
    archive = dest.parent / (dest.name + ".zip")
    if dest.exists() or archive.exists():
        raise SystemExit("Choose a new output directory and ZIP name.")
    files = {
        "LICENSE": here.parent / "LICENSE",
        "LICENSE-GameNetworkingSockets": here.parent / "third_party/GameNetworkingSockets/LICENSE",
        "xenia/" + exe.name: exe,
        "xenia/patches/" + patch.name: patch,
    }
    for name in launchers:
        files[name] = templates / name
    for source in files.values():
        if not source.is_file() or source.is_symlink():
            raise SystemExit(f"Missing or linked package input {source}")
    dest.mkdir()
    (dest / "xenia" / "patches").mkdir(parents=True)
    with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as z:
        for name, source in files.items():
            target = dest / name
            if name.endswith(".cmd"):
                target.write_bytes(source.read_text(encoding="utf-8").replace("\n", "\r\n").encode())
            else:
                shutil.copy2(source, target)
            z.write(target, f"{dest.name}/{name}")
        marker = dest / "xenia/portable.txt"
        marker.touch()
        z.write(marker, f"{dest.name}/xenia/portable.txt")
    print(archive)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: package.py PATH_TO_EXE NEW_OUTPUT_DIRECTORY")
    package(Path(sys.argv[1]), Path(sys.argv[2]))
