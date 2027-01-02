"""Check emitted symbols rather than trying to parse C source."""
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from orre_wraps import checked_flags


class Wrappers(unittest.TestCase):
    def check(self, requested, symbols, macho=False):
        return checked_flags(requested, "-Wl,--wrap=Reserved", symbols, macho, "build",
                             {1: "Draw", 2: "Battle", 3: "Port", 4: "Runtime", 5: "Host", 6: "Data"},
                             dict(Draw="T", Battle="T", Port="T", Runtime="T", Host="T", Data="D"),
                             {name: ["build/obj/" + group + "/menu.o"] for name, group in [
                                 ("Draw", "game"), ("Battle", "rel"), ("Port", "port"),
                                 ("Runtime", "game"), ("Host", "game"), ("Data", "game")]},
                             {"Host": "T"}, {"Host": ["build/host/main.c.o"]}, {"Runtime"})

    def test_selected_targets(self):
        for prefix in ("", "_"):
            symbols = f"0 T {prefix}orre_game\n0 T {prefix}__wrap_Draw\nU {prefix}__real_Draw\n0 T {prefix}__wrap_Battle"
            self.assertEqual(self.check(["Draw", "Battle"], symbols, bool(prefix)), ",--wrap=Draw,--wrap=Battle")
        for target in ("Port", "Host", "Runtime", "Data", "Unknown", "Reserved"):
            with self.subTest(target=target), self.assertRaisesRegex(ValueError, "eligible|already wraps"):
                self.check([target], "0 T orre_game\n0 T __wrap_" + target)

    def test_undeclared_and_conflicting_symbols(self):
        for symbol in ("0 T __wrap_Draw", "U __real_Battle", "0 T __real_Draw",
                       "0 T Draw", "0 T Host", "0 T Runtime", "0 D __wrap_Draw"):
            with self.subTest(symbol=symbol), self.assertRaises(ValueError):
                self.check([], "0 T orre_game\n" + symbol)

    @unittest.skipUnless(shutil.which("cc") and shutil.which("nm"), "requires cc and nm")
    def test_compiled_macros_and_comments(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "hooks.h").write_text("""
                // void __wrap_Battle(void);
                #define HOOK(n) void __wrap_ ## n(void) {}
                HOOK(Draw)
            """)
            (root / "game.c").write_text('#include "hooks.h"\nvoid orre_game(void) {}\n')
            subprocess.run(["cc", "-c", "game.c", "-o", "entry.o"], cwd=root, check=True)
            symbols = subprocess.check_output(["nm", "-g", "entry.o"], cwd=root, text=True)
            mac = sys.platform == "darwin"
            self.assertEqual(self.check(["Draw"], symbols, mac), ",--wrap=Draw")
            for requested in ([], ["Battle"], ["Draw", "Battle"]):
                with self.assertRaisesRegex(ValueError, "Compiled wrappers differ"):
                    self.check(requested, symbols, mac)
