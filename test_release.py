"""Release tests, not an acoustic benchmark. Runs without downloading anything."""
import json
import math
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

from comparar21 import avaliar
from contrato import triagem, iou

ROOT = Path(__file__).resolve().parent

class ReleaseTests(unittest.TestCase):
    def test_critical_negation(self):
        r = avaliar("nao confirmado", "confirmado")
        self.assertEqual(r["estado"], "DIVERGENCIA")
        self.assertTrue(r["revisao_obrigatoria"])
        self.assertFalse(r["confirmado"])
        self.assertFalse(r["envio"])

    def test_numeric(self):
        self.assertEqual(avaliar("duas", "doze")["estado"], "DIVERGENCIA")
        self.assertEqual(avaliar("quinze", "15")["estado"], "CONFERIR_ORIGINAL")

    def test_agreement_is_not_confirmation(self):
        r = avaliar("aberto", "aberto")
        self.assertTrue(r["revisao_obrigatoria"])
        self.assertFalse(r["confirmado"])
        self.assertFalse(r["envio"])

    def test_veto(self):
        self.assertEqual(avaliar("a", "a", vad=False)["estado"], "FALA_NAO_CONFIRMADA")

    def test_invalid_sample_count(self):
        for n in (0, -1, True, 1.5, float("nan"), None, "10"):
            with self.subTest(n=n):
                calls = []
                result = triagem(lambda: calls.append(1) or [], n)
                self.assertEqual(calls, [])
                self.assertEqual(result, dict(estado="REVISAR_FALHA", intervalos=[],
                                              abster=True, confirmar=False))
        self.assertEqual(triagem(lambda: [], 1)["estado"], "RASCUNHO")

    def test_detector_cannot_change_validated_intervals(self):
        samples = []
        draft = triagem(lambda: samples, 4)
        samples.append([1, 3])
        review = triagem(lambda: samples, 4)
        samples[0][1] = 5
        samples.clear()
        self.assertEqual(draft["intervalos"], [])
        self.assertFalse(draft["abster"])
        self.assertEqual(review["intervalos"], [[1, 3]])
        self.assertTrue(review["abster"])
        self.assertFalse(review["confirmar"])

    def test_fail_closed(self):
        self.assertTrue(triagem(lambda: None, 50)["abster"])
        self.assertTrue(triagem(lambda: [[-1, 2]], 50)["abster"])
        self.assertFalse(triagem(lambda: [], 50)["confirmar"])
        self.assertEqual(iou([1, 2], [1, 2]), 1)

    def test_fixture_geometry(self):
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            for x in ("montar.py", "partes.json"):
                shutil.copyfile(ROOT / x, tmp / x)
            for x in ("partes", "stems", "novos"):
                (tmp / x).mkdir()
            keys = json.loads((tmp / "partes.json").read_text(encoding="utf-8"))
            self.assertEqual(len(keys), 13)
            # Non-speech waveform inputs, intentionally NOT benchmark fixtures.
            for j, k in enumerate(keys):
                samples = [round(1800*math.sin(2*math.pi*(201+j*19)*i/16000+0.5)) for i in range(24000)]
                with wave.open(str(tmp/"partes"/(k+".wav")), "wb") as w:
                    w.setparams((1,2,16000,0,"NONE",""))
                    w.writeframes(struct.pack("<%dh" % len(samples), *samples))
            proc = subprocess.run([sys.executable, "-B", "montar.py"], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            self.assertEqual(len(list((tmp / "stems").glob("*.wav"))), 48)
            self.assertEqual(len(list((tmp / "novos").glob("*.wav"))), 26)
            truth = json.loads((tmp / "limites.json").read_text(encoding="utf-8"))
            energy = json.loads((tmp / "energia.json").read_text(encoding="utf-8"))
            self.assertEqual(sum(bool(v.get("overlap")) for v in truth.values()), 18)
            self.assertEqual(len(energy), 18)

if __name__ == "__main__":
    unittest.main(verbosity=2)