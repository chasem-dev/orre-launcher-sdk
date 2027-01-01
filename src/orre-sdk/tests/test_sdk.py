import base64
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sdk


class Campaign(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="An author's project ")
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "test-quest"
        sdk.init(self.root)
        self.file = self.root / "orre.json"
        self.data = sdk.project(self.root)

    def git(self, *args):
        subprocess.run(["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                        "-c", "commit.gpgsign=false", *args], cwd=self.root, check=True)

    def test_starter(self):
        (self.root / "local.env").write_text("touch sourced")
        subprocess.run(["bash", str(sdk.SDK.parent.parent / "orre"), "validate", str(self.root)], check=True)
        self.assertFalse((self.root / "sourced").exists())
        self.assertEqual(self.data["id"], "test-quest")
        with self.assertRaises(FileExistsError):
            sdk.init(self.root)
        with self.assertRaises(ValueError):
            sdk.init(self.root.parent / "Bad Project")

    def test_scriptless_starter(self):
        for name in ("orre", "src/orre-sdk", "src/build.sh", "src/play.sh", "build.sh", "play.sh", "LICENSE"):
            self.assertFalse((self.root / name).exists())
        for name in ("src/build.sh", "src/play.sh", "src/game/tool.py", "src/assets/inject.dll", "src/game/CMakeLists.txt"):
            path = self.root / name
            path.write_text("unexpected")
            with self.assertRaisesRegex(ValueError, "Unsupported source"):
                sdk.project(self.root)
            path.unlink()

    def test_game_registration_and_declared_data(self):
        (self.root / "src/game/levels.h").write_text("int demo;")
        (self.root / "src/assets/map.bin").write_bytes(b"map")
        with self.assertRaisesRegex(ValueError, "List every"):
            sdk.project(self.root)
        self.data["outputs"] = ["assets/map.bin"]
        self.file.write_text(json.dumps(self.data))
        with patch("sdk.subprocess.run") as run:
            sdk.overlay(self.root, sdk.project(self.root), self.root.parent / "engine")
            self.assertEqual(run.call_args.args[0][3], str(sdk.SDK / "register.py"))
        self.assertEqual((self.root / "preview/assets/map.bin").read_bytes(), b"map")
        (self.root / "src/game.c").unlink()
        with self.assertRaisesRegex(ValueError, "Missing src/game.c"):
            sdk.project(self.root)

    def test_shelf_artwork(self):
        png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")
        self.data.update(logo="art/title.png", background="src/art/sky.png")
        self.file.write_text(json.dumps(self.data))
        for field in ("logo", "background"):
            path = self.root / self.data[field]
            path.parent.mkdir(parents=True)
            path.write_bytes(png)
        (self.root / "art/private.png").write_bytes(png)
        data = sdk.project(self.root)
        self.assertEqual(sdk.check_artwork(self.root, data), {"art/title.png", "src/art/sky.png"})
        self.assertNotIn("art/sky.png", sdk.sources(self.root, data))
        self.git("init", "-q")
        self.git("add", "src", "orre.json", "art/private.png")
        self.git("commit", "-qm", "project")
        with self.assertRaisesRegex(ValueError, "Commit the declared artwork"):
            sdk.package(self.root, data)
        self.git("add", "art/title.png")
        self.git("commit", "-qm", "art")
        sdk.package(self.root, data)
        with tarfile.open(next((self.root / "preview").glob("*.tar.gz"))) as archive:
            images = {name.split("/", 1)[1] for name in archive.getnames() if name.endswith(".png")}
            self.assertEqual(images, {"art/title.png", "src/art/sky.png"})
        logo = self.root / data["logo"]
        logo.write_bytes(png + b"changed")
        with self.assertRaisesRegex(ValueError, "Commit your project source"):
            sdk.package(self.root, data)
        for invalid in (b"html", bytes(len(png)), png[:16] + (4097).to_bytes(4, "big") + png[20:]):
            logo.write_bytes(invalid)
            with self.assertRaises(ValueError):
                sdk.check_artwork(self.root, data)
        logo.unlink()
        with self.assertRaisesRegex(ValueError, "Missing artwork"):
            sdk.check_artwork(self.root, data)
        # Shelf files are optional in a staged build.
        sdk.project(self.root)

    def test_oversized_and_linked_artwork(self):
        logo = self.root / "logo.png"
        with logo.open("wb") as file:
            file.truncate(8 * 1024 * 1024 + 1)
        with self.assertRaisesRegex(ValueError, "Invalid artwork size"):
            sdk.check_artwork(self.root, {"logo": "logo.png"})
        try:
            (self.root / "art").symlink_to(self.root, target_is_directory=True)
        except OSError as error:
            if getattr(error, "winerror", None) == 1314:
                self.skipTest("Windows has not granted permission to create symbolic links")
            raise
        with self.assertRaisesRegex(ValueError, "Unexpected artwork link"):
            sdk.check_artwork(self.root, {"logo": "art/logo.png"})

    def test_bad_artwork_paths(self):
        for name in (None, [], 5, "https://site/image.png", "x.svg", "/logo.png", "x/../logo.png",
                     "discs/file.png", "preview/art.png", "x" * 157 + ".png"):
            with self.subTest(name=name), self.assertRaises(ValueError):
                self.file.write_text(json.dumps({**self.data, "logo": name}))
                sdk.project(self.root)

    def test_wrapped_engine_functions(self):
        code = self.root / "src/game/hooks.inc"
        code.write_text("void __real_FlashSystemDraw(void);\nvoid __wrap_FlashSystemDraw(void) { __real_FlashSystemDraw(); }\n")
        with self.assertRaisesRegex(ValueError, "differ: FlashSystemDraw"):
            sdk.project(self.root)
        for wraps in (["FlashSystemDraw", "FlashSystemDraw"], ["FlashSystemDraw,--defsym=x"], "FlashSystemDraw", [1]):
            self.data["wraps"] = wraps
            self.file.write_text(json.dumps(self.data))
            with self.assertRaisesRegex(ValueError, "engine function names"):
                sdk.project(self.root)
        self.data["wraps"] = ["FlashSystemDraw", "FlashSystemInit"]
        self.file.write_text(json.dumps(self.data))
        with self.assertRaisesRegex(ValueError, "differ: FlashSystemInit"):
            sdk.project(self.root)
        self.data["wraps"] = ["FlashSystemDraw"]
        self.file.write_text(json.dumps(self.data))
        self.assertEqual(sdk.project(self.root)["wraps"], ["FlashSystemDraw"])

    def test_graphics_are_off_unless_listed(self):
        def listed(value):
            self.data["graphics"] = value
            self.file.write_text(json.dumps(self.data))
            return sdk.project(self.root)

        def shown():
            return subprocess.check_output([sys.executable, str(sdk.SDK / "sdk.py"), "graphics", str(self.root)], text=True)

        self.assertNotIn("graphics", self.data)
        self.assertEqual(shown().strip(), "")
        for wrong in ("vulkan", ["metal"], ["vulkan", "vulkan"], [1], [["vulkan"]]):
            with self.assertRaisesRegex(ValueError, "graphics may list"):
                listed(wrong)
        with self.assertRaisesRegex(ValueError, "needs vulkan"):
            listed(["light"])
        self.assertEqual(listed(["vulkan", "light"])["graphics"], ["vulkan", "light"])
        self.assertEqual(shown().strip(), "vulkan light")

    def test_reject_source_link(self):
        try:
            (self.root / "src/game/other.h").symlink_to(self.file)
        except OSError as error:
            if getattr(error, "winerror", None) == 1314:
                self.skipTest("Windows has not granted permission to create symbolic links")
            raise
        with self.assertRaisesRegex(ValueError, "Unexpected link"):
            sdk.project(self.root)

    def test_tracked_tools_cannot_run(self):
        self.git("init", "-q")
        binary = self.root / ".deps/venv/bin/python"
        binary.parent.mkdir(parents=True)
        binary.write_text("exit 73")
        self.git("add", "-f", ".deps")
        result = subprocess.run(["bash", str(sdk.SDK.parent.parent / "orre"), "check", str(self.root)],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Remove tracked tools", result.stderr)

    def test_beta_2_project_compatibility(self):
        self.data["sdkRelease"] = "1.0.0-beta.2"
        self.file.write_text(json.dumps(self.data))
        self.assertEqual(sdk.project(self.root), self.data)
        for pin in ("1.0.0-beta.1", "1.0.0-beta.4", "1.0.0"):
            with self.subTest(pin=pin), self.assertRaisesRegex(ValueError, "Expected SDK"):
                self.file.write_text(json.dumps({**self.data, "sdkRelease": pin}))
                sdk.project(self.root)

    def test_version_pin(self):
        self.assertEqual(self.data["sdkRelease"], sdk.VERSION)
        for version in ("1.0.0", "1.5.0-beta.2", "1.5.1"):
            sdk.check_release(version)
        for invalid in (None, 1, "latest", "1.0", "1.02.3", "1.0.0-beta.0", "1.2.3-beta.1", "2.0.0"):
            with self.subTest(version=invalid), self.assertRaises(ValueError):
                sdk.check_release(invalid)
        self.data["sdkRelease"] = "1.99.0"
        self.file.write_text(json.dumps(self.data))
        with self.assertRaisesRegex(ValueError, "Expected SDK"):
            sdk.project(self.root)
        self.data.pop("sdkRelease")
        self.file.write_text(json.dumps(self.data))
        with self.assertRaisesRegex(ValueError, "sdkRelease"):
            sdk.project(self.root)

    def test_bad_manifest(self):
        for key, value in [("sdkVersion", True), ("sdkVersion", 2), ("id", "../test"),
                           ("outputs", ["../saved"]), ("outputs", ["C:\\secret"]), ("engine", "other"),
                           ("inputs", {**self.data["inputs"], "play": ["xd", "ultra"]}),
                           ("inputs", {**self.data["inputs"], "build": []}), ("command", "run")]:
            with self.subTest(key=key, value=value), self.assertRaises(ValueError):
                self.file.write_text(json.dumps({**self.data, key: value}))
                sdk.project(self.root)
        self.file.write_text('{"id":"one","id":"two"}')
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            sdk.project(self.root)

    def test_input_and_outputs(self):
        image = self.root / "discs/GXXE01.iso"
        header = bytearray(512)
        header[:6] = b"GXXE01"
        header[28:32] = bytes.fromhex("c2339f3d")
        image.write_bytes(header)
        with patch.dict(os.environ, {"ORRE_XD": str(image), "ORRE_COLOSSEUM": str(image), "ORRE_WINDOWS": ""}):
            sdk.check_input("xd")
            with self.assertRaisesRegex(ValueError, "GC6E01"):
                sdk.check_input("colosseum")
            preview = self.root / "preview"
            preview.mkdir()
            (preview / "test-quest-xd").write_bytes(b"exe")
            self.data["outputs"] = ["art.bin"]
            (preview / "art.bin").touch()
            with self.assertRaisesRegex(ValueError, "art.bin"):
                sdk.verify_outputs(self.root, self.data)
            (preview / "art.bin").write_bytes(b"art")
            sdk.verify_outputs(self.root, self.data)

    def test_cartridge(self):
        image = self.root / "discs/ultra.3ds"
        header = bytearray(1024)
        header[256:260] = b"NCSD"
        header[288] = 1
        header[768:772] = b"NCCH"
        header[848:858] = b"CTR-P-A2BA"
        with patch.dict(os.environ, {"ORRE_ULTRA": str(image)}):
            image.write_bytes(header)
            with self.assertRaisesRegex(ValueError, "decrypted"):
                sdk.check_input("ultra")
            header[911] = 4
            image.write_bytes(header)
            sdk.check_input("ultra")

    def test_package_only_committed_source(self):
        self.git("init", "-q")
        for name in ["local.env", "discs/data", ".deps/cache", "preview/save", "personal.txt"]:
            file = self.root / name
            file.parent.mkdir(exist_ok=True)
            file.write_bytes(b"private")
        (self.root / "LICENSE").write_text("Campaign license")
        self.git("add", ".")
        self.git("commit", "-qm", "starter")
        sdk.package(self.root, self.data)
        with tarfile.open(self.root / "preview/test-quest-0.1.0.tar.gz") as archive:
            names = archive.getnames()
            self.assertIn("test-quest-0.1.0/orre.json", names)
            self.assertIn("test-quest-0.1.0/.gitattributes", names)
            self.assertEqual(archive.extractfile("test-quest-0.1.0/LICENSE").read(), b"Campaign license")
            self.assertFalse(any(name.endswith(("/orre", ".sh", ".py")) for name in names))
            self.assertFalse(any(name.endswith(("local.env", "/data", "/cache", "/save", ".txt")) for name in names))
        (self.root / "src/leak.3ds").touch()
        self.git("add", "-f", "src/leak.3ds")
        with self.assertRaisesRegex(ValueError, "Commit"):
            sdk.package(self.root, self.data)
        self.git("commit", "-qm", "bad file")
        with self.assertRaisesRegex(ValueError, "leak"):
            sdk.package(self.root, self.data)
