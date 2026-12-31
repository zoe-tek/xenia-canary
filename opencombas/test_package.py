"""Check the standalone archive without a game or personal installation."""
from pathlib import Path
import tempfile
import tomllib
import unittest
import zipfile

from package import package


class PackageTest(unittest.TestCase):
    def test_tracked_patch_only(self):
        root = Path(__file__).resolve().parent.parent
        name = "534507D4  - Chromehounds.patch.toml"
        expected = (root / "resources" / "patches" / name).read_bytes()
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            exe = base / "xenia_canary_netplay.exe"
            exe.write_bytes(b"test placeholder")
            (base / "patches").mkdir()
            (base / "patches" / name).write_bytes(b"local override")
            dest = base / "Graphics7"
            package(exe, dest)
            relative = "xenia/patches/" + name
            self.assertEqual((dest / relative).read_bytes(), expected)
            with zipfile.ZipFile(base / "Graphics7.zip") as archive:
                packaged = archive.read("Graphics7/" + relative)
                self.assertEqual(packaged, expected)
                # The three offsets belong to the prototype. An updated game
                # shares its title ID but has different code at each offset.
                patch = tomllib.loads(packaged.decode("utf-8"))
                self.assertEqual(patch["title_id"].upper(), "534507D4")
                hashes = patch["hash"]
                if isinstance(hashes, str):
                    hashes = [hashes]
                self.assertEqual({int(h, 16) for h in hashes}, {0xEC12F1293810BF8F})
                self.assertEqual(
                    sorted(path for path in archive.namelist()
                           if path.startswith("Graphics7/xenia/")),
                    sorted("Graphics7/xenia/" + item for item in (
                        "patches/" + name, "portable.txt", exe.name,
                        "xenia-canary-netplay.config.toml",
                    )),
                )


if __name__ == "__main__":
    unittest.main()
