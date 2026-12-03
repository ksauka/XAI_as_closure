"""The frozen final pipeline runs end to end on synthetic data and recovers a planted effect."""

import csv
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "analysis" / "study2" / "final"
RSCRIPT = os.environ.get("RSCRIPT", str(Path.home() / "miniconda3/envs/xai-r/bin/Rscript"))


def rows(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


@unittest.skipUnless(Path(RSCRIPT).exists() or shutil.which("Rscript"), "R is not installed")
class FinalPipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        env = {**os.environ, "PYTHONPATH": str(ROOT / "src"), "PY": sys.executable, "RSCRIPT": RSCRIPT}
        subprocess.run([sys.executable, str(FINAL / "make_synthetic.py"), str(cls.tmp / "data"),
                        "--n", "640", "--seed", "7"], check=True, env=env, capture_output=True)
        subprocess.run(["bash", str(FINAL / "run_final.sh"), str(cls.tmp / "data"), str(cls.tmp / "out")],
                       check=True, env=env, capture_output=True)
        cls.models = rows(cls.tmp / "out" / "models" / "model_coefficients.csv")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def coefficient(self, model, term, population="primary"):
        return next(r for r in self.models
                    if r["model"] == model and r["term"] == term and r["population"] == population)

    def test_holm_family_is_h1_and_h3_only(self):
        holm = rows(self.tmp / "out" / "models" / "h1_h3_holm.csv")
        self.assertEqual(sorted(r["hypothesis"] for r in holm), ["H1", "H3"])
        for r in holm:
            self.assertGreaterEqual(float(r["p_holm"]), float(r["p"]))

    def test_planted_explanation_effect_lowers_correct_self_reliance(self):
        # make_synthetic raises AI following under explanation, so H5a must be below zero.
        self.assertLess(float(self.coefficient("self_reliance_H5a_H5c", "E")["estimate"]), 0)
        self.assertGreater(float(self.coefficient("ai_reliance_H5b", "E")["estimate"]), 0)

    def test_every_population_is_fitted_for_the_hypothesis_models(self):
        for model in ("primary_appropriate_reliance", "self_reliance_H5a_H5c", "ai_reliance_H5b"):
            for population in ("primary", "sensitivity_a", "sensitivity_b"):
                self.assertTrue(self.coefficient(model, "E", population)["estimate"])

    def test_scale_models_cover_ppbe_trust_and_ant_only(self):
        out = self.tmp / "out" / "models"
        scales = rows(out / "x6_11_scale_models.csv")
        self.assertEqual({r["scale"] for r in scales}, {"ppbe", "trust", "ant"})
        self.assertEqual(len(scales), 21)  # 7 effects of the 2x2x2 design per scale
        # make_synthetic raises PPBE with explanation, so the E difference is positive.
        ppbe_e = next(r for r in scales if r["scale"] == "ppbe" and r["term"] == "E")
        self.assertGreater(float(ppbe_e["difference"]), 0)
        terms = {r["term"] for r in self.models}
        self.assertFalse(any("agency" in term for term in terms))
        omega = {r["scale"] for r in rows(out / "scale_omega.csv")}
        self.assertEqual(omega, {"ppbe", "ant", "trust"})

    def test_participant_level_text_stays_beside_the_data(self):
        out = self.tmp / "out"
        self.assertFalse(list(out.rglob("hand_coding_sample.csv")))
        self.assertFalse((out / "derived").exists())
        self.assertTrue((self.tmp / "data" / "hand_coding" / "hand_coding_sample.csv").exists())


if __name__ == "__main__":
    unittest.main()
