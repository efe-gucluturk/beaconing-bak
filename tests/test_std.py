import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import beaconingbak as m  # noqa: E402

SAMPLE = Path(__file__).resolve().parent.parent / "samples" / "ornek.csv"


class StdTests(unittest.TestCase):
    def test_garbage_does_not_crash(self):
        for t in ("", "\x00\x01\x02", "=" * 100000, "a " * 100000, "(" * 5000, "\n" * 100000, "é" * 50000, "{{[[[[" * 5000):
            self.assertIsInstance(m.audit(t + "\n"), list)

    def test_cli_exit_codes(self):
        self.assertEqual(m.main([str(SAMPLE)]), 1)
        self.assertEqual(m.main([str(SAMPLE.parent / "yok.txt")]), 2)



class BeaconTests(unittest.TestCase):
    def test_irregular_clean(self):
        ts = [0, 7, 100, 130, 900, 1000, 2500, 2600]
        t = "".join(f"{1700000000 + x},a,b\n" for x in ts)
        self.assertEqual(m.audit(t), [])

    def test_regular_high(self):
        t = "".join(f"{1700000000 + 60 * i},a,b\n" for i in range(8))
        self.assertEqual(m.audit(t)[0][0], "YÜKSEK")

    def test_jitter_medium(self):
        t = "".join(f"{1700000000 + 60 * i + (i % 3) * 6},a,b\n" for i in range(10))
        self.assertEqual(m.audit(t)[0][0], "ORTA")

    def test_few_events_ignored(self):
        t = "".join(f"{1700000000 + 60 * i},a,b\n" for i in range(4))
        self.assertEqual(m.audit(t), [])

if __name__ == "__main__":
    unittest.main()
