import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"wan"))
from run_windows import passes, PORTS
class WanTests(unittest.TestCase):
    def test_calibration_gate(self):
        self.assertTrue(passes(30,30.0))
        self.assertFalse(passes(30,0.0))
        self.assertTrue(passes(1,1.0))
        self.assertFalse(passes(1,0.0))
        self.assertFalse(passes(0,8.0))
    def test_all_ports_distinct(self):
        self.assertEqual(len(PORTS),65)
        self.assertEqual(len(set(PORTS)),65)
