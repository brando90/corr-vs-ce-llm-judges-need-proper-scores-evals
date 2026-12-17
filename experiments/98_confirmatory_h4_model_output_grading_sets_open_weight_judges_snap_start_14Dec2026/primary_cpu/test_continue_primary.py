"""Offline tests with toy records. No model, human counts or analysis."""
import hashlib
from pathlib import Path
import tempfile
import unittest

import continue_primary as c


class TestPreflight(unittest.TestCase):
    def test_inventory_and_probabilities(self):
        idx = {"a": {"set": "s", "K": 2}}
        row = dict(id="a", judge="j", set="s", p_raw=[.7, .3], n_tokens=6,
                   cand_mass=.9, mass_direct=.7, mass_via_space=.2)
        c.check_rows([row], "j", idx)
        for bad in ([], [row, row], [dict(row, judge="wrong")], [dict(row, id="b")],
                    [dict(row, set="foreign")], [dict(row, n_tokens=16385)],
                    [dict(row, p_raw=[float("nan"), 0])], [dict(row, p_raw=[1])],
                    [dict(row, cand_mass=.3)]):
            with self.assertRaises(ValueError):
                c.check_rows(bad, "j", idx)

    def test_pin_and_resume(self):
        row = dict(judge="j", revision="r", registration_commit=c.REG, stopped=None, resumed_from=1,
                   prompt_template_sha256=c.PROMPT, per_set={"s": dict(n_done=2, stopped=None)})
        c.check_status(row, "j", "r", {"s": 3})
        for bad in (dict(row, revision="x"), dict(row, stopped="deadline"), dict(row, resumed_from=0),
                    dict(row, registration_commit="x"), dict(row, prompt_template_sha256="x"),
                    dict(row, per_set={"s": dict(n_done=2, stopped="token_cap")})):
            with self.assertRaises(ValueError):
                c.check_status(bad, "j", "r", {"s": 3})

    def test_terminal_and_integrity(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            data = root / "out_analysis"
            data.mkdir()
            (data / "out").write_bytes(b"data")
            receipt = root / "STATUS"
            receipt.write_text("PRIMARY FORECASTS COMPLETE (7 x 3572 = 25004) test\n")
            manifest = root / "OUT_SHA256SUMS.txt"
            line = hashlib.sha256(b"data").hexdigest() + "  out\n"
            manifest.write_text(line)
            c.snapshot(root, root / "ok", {"out"})
            for bad in (line * 2, line.replace("out", "../out"), "", "0" * 64 + "  out\n"):
                manifest.write_text(bad)
                with self.assertRaises(ValueError):
                    c.snapshot(root, root / "bad", {"out"})
            manifest.write_text(line)
            receipt.write_text("FAILED 75")
            with self.assertRaises(ValueError):
                c.snapshot(root, root / "unfinished", {"out"})


if __name__ == "__main__":
    unittest.main()
