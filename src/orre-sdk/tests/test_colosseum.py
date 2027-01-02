"""A second host uses the same registration API. No game or network access."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import sdk


class Colosseum(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix="Orre SDK QA ")
        self.addCleanup(tmp.cleanup)
        self.project = Path(tmp.name) / "my-quest"
        sdk.init(self.project, "colosseum")
        self.data = sdk.project(self.project)

    def test_init_cli(self):
        target = self.project.parent / "other-quest"
        cli = [sys.executable, "-I", "-B", str(sdk.SDK / "sdk.py")]
        subprocess.run([*cli, "init", "--engine", "colosseum", str(target)], check=True)
        self.assertEqual(sdk.project(target)["engine"], "colosseum")
        result = subprocess.run([*cli, "validate", "--engine", "xd", str(target)],
                                capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Only init accepts --engine", result.stderr)

    def test_exclusive_disc(self):
        self.assertEqual(self.data["engine"], "colosseum")
        for key in ("build", "play"):
            self.assertEqual(self.data["inputs"][key], ["colosseum"])
            for bad in ([], ["xd"], ["xd", "colosseum"], ["ultra"]):
                self.data["inputs"][key] = bad
                (self.project / "orre.json").write_text(json.dumps(self.data))
                with self.assertRaises(ValueError):
                    sdk.project(self.project)
            self.data["inputs"][key] = ["colosseum"]
        image = self.project / "discs" / "disc.bin"
        with patch.dict(os.environ, {"ORRE_COLOSSEUM": str(image), "ORRE_XD": ""}):
            for code, rev in ((b"GXXE01", 0), (b"GC6E01", 1), (b"GC6E01", 0)):
                header = bytearray(512)
                header[:6], header[7], header[28:32] = code, rev, bytes.fromhex("c2339f3d")
                image.write_bytes(header)
                if rev or code == b"GXXE01":
                    with self.assertRaises(ValueError):
                        sdk.check_input("colosseum")
                else:
                    sdk.check_input("colosseum")

    def test_verify_selects_host(self):
        preview = self.project / "preview"
        preview.mkdir()
        for platform, suffix in (("", ""), ("1", ".exe")):
            with patch.dict(os.environ, {"ORRE_WINDOWS": platform}):
                (preview / ("my-quest-xd" + suffix)).write_bytes(b"x")
                with self.assertRaises(ValueError):
                    sdk.verify_outputs(self.project, self.data)
                (preview / ("my-quest-colosseum" + suffix)).write_bytes(b"x")
                sdk.verify_outputs(self.project, self.data)

    def test_verify_direct_cli(self):
        preview = self.project / "preview"
        preview.mkdir()
        suffix = ".exe" if os.name == "nt" else ""
        (preview / ("my-quest-colosseum" + suffix)).write_bytes(b"fixture")
        env = os.environ.copy()
        env.pop("ORRE_WINDOWS", None)
        cmd = [sys.executable, "-I", "-B", str(sdk.SDK / "sdk.py"), "verify", str(self.project)]
        self.assertEqual(subprocess.check_output(cmd, text=True, env=env).strip(), "my-quest")

    def test_callbacks(self):
        root = self.project.parent
        host = root / "host"
        host.mkdir()
        (host / "main.c").write_text("    low_memory();\n")
        (host / "cheathooks.c").write_text("    const int free = free_to_walk();\n")
        (host / "coop.c").write_text("    return result;\n}\n")
        (root / "tools").mkdir()
        link = root / "tools/link.py"
        link.write_text("# sms_gx's Vulkan backend needs glslang")
        sdk.overlay(self.project, self.data, root)
        self.assertIn("checked_flags([], WRAP", link.read_text())
        self.assertTrue((root / "tools/orre_wraps.py").is_file())
        self.assertIn("orre_boot();", (host / "main.c").read_text())
        self.assertIn("orre_update(free)", (host / "cheathooks.c").read_text())
        self.assertIn("orre_result(id,result)", (host / "coop.c").read_text())
        self.assertTrue((host / "orre_entry.c").is_file())
        self.assertFalse((root / "patches").exists())
        self.assertIn("ORRE_COLOSSEUM_HOST", (host / "orre_identity.h").read_text())
        cmd = [sys.executable, "-I", "-B", str(sdk.SDK / "sdk.py"), "engine", str(self.project)]
        self.assertEqual(subprocess.check_output(cmd, text=True).strip(), "colosseum")

    def test_native_contract(self):
        root = self.project.parent
        (root / "orre_identity.h").write_text(
            '#define ORRE_GAME_ID "my-quest"\n#define ORRE_COLOSSEUM_HOST 1\n')
        for name in ("orre_game.h", "orre_runtime.c"):
            (root / name).write_bytes((sdk.SDK / name).read_bytes())
        (root / "test.c").write_text(r"""
#include "orre_runtime.c"
#include <assert.h>
void colo_log(const char *s, ...) { (void)s; }
void colo_fatal(const char *s, ...) { (void)s; abort(); }
static int ready, returned;
static int enter(int key, const char *door) { return key == 8 && !strcmp(door,"boot"); }
static int tick(int free) { ready += free; return 0; }
static void finish(uint32_t id, uint32_t status) { returned += id == 7 && status == 2; }
static void leave(void) { abort(); }
static OrreLevel levels[] = {{"village",8,enter}};
static OrreGame game = {
    .api=ORRE_GAME_API, .size=sizeof(OrreGame), .id=ORRE_GAME_ID,
    .levels=levels, .count=1, .start="village", .update=tick, .battle_return=finish
};
const OrreGame *orre_game(void) { return &game; }
int main(void) {
    game.field_floor=6; assert(!register_game(&game)); game.field_floor=0;
    game.leave_floor=leave; assert(!register_game(&game)); game.leave_floor=NULL;
    orre_boot();
    assert(orre_current()==levels);
    assert(!orre_update(0) && !orre_update(1) && ready==1);
    orre_result(7,2); assert(returned==1);
    return 0;
}
""")
        subprocess.run(["cc", "-std=c11", "-Wall", "-Wextra", "-Werror", "test.c", "-o", "test"],
                       cwd=root, check=True)
        subprocess.run([root / "test"], cwd=root, check=True)
