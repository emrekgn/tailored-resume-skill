"""PDF checks the eval runner can't do: its sandbox blocks shell writes, so build_resume.py can't run there.

Builds every fixture resume on A4 and asserts it prints as exactly one A4 page.
Run from the repo root: python3 -m unittest discover tests
"""
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUILD = ROOT / "skills/tailored-resume/scripts/build_resume.py"
RESUMES = [ROOT / "skills/tailored-resume/assets/example-resume.md"] + sorted(
    p for p in ROOT.glob("evals/*/files/*.md") if p.read_text(encoding="utf-8").startswith("# ") and "\n## Experience" in p.read_text(encoding="utf-8")
)


@unittest.skipUnless(shutil.which("pdfinfo"), "needs poppler-utils (pdfinfo)")
class BuildResumeTest(unittest.TestCase):
    def test_fixtures_print_as_one_a4_page(self):
        self.assertGreater(len(RESUMES), 1)
        with tempfile.TemporaryDirectory() as tmp:
            for md in RESUMES:
                with self.subTest(md.relative_to(ROOT)):
                    pdf = pathlib.Path(tmp) / f"{md.parent.parent.name}-{md.stem}.pdf"
                    r = subprocess.run([sys.executable, str(BUILD), str(md), "--paper", "a4", "-o", str(pdf)],
                                       capture_output=True, text=True)
                    if "No Chrome" in r.stderr:
                        self.skipTest("no Chrome/Chromium/Edge found")
                    self.assertEqual(r.returncode, 0, r.stderr)
                    info = subprocess.run(["pdfinfo", str(pdf)], capture_output=True, text=True).stdout
                    self.assertEqual(re.search(r"^Pages:\s+(\d+)", info, re.M).group(1), "1")
                    w, h = map(float, re.search(r"^Page size:\s+([\d.]+) x ([\d.]+)", info, re.M).groups())
                    self.assertAlmostEqual(w, 595, delta=2)  # A4 in points
                    self.assertAlmostEqual(h, 842, delta=2)


if __name__ == "__main__":
    unittest.main()
