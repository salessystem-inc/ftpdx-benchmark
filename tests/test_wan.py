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

class PacketCalibrationTests(unittest.TestCase):
    def test_packet_samples_and_delay(self):
        from packet_calibration import parse_ping,passes
        base=parse_ping("8 packets transmitted, 8 received, 0% packet loss\nrtt min/avg/max/mdev = 0.032/0.045/0.056/0.006 ms")
        observed=parse_ping("8 packets transmitted, 8 received, 0% packet loss\nrtt min/avg/max/mdev = 30.037/30.106/30.161/0.038 ms")
        self.assertTrue(passes(30,base,observed))
        self.assertFalse(passes(50,base,observed))
    def test_reliability_observed_loss(self):
        from reliability_report import loss_record
        self.assertEqual(loss_record("1000 packets transmitted, 995 received")["observed_loss_percent"],.5)
    def test_timestamped_pause(self):
        from reliability_report import pause_record
        t="[1000.0] 64 bytes from 192.0.2.2: icmp_seq=1 ttl=64 time=30 ms\n[1000.2] 64 bytes from 192.0.2.2: icmp_seq=2 ttl=64 time=30 ms\n[1003.4] 64 bytes from 192.0.2.2: icmp_seq=18 ttl=64 time=30 ms"
        self.assertTrue(pause_record(t,3)["qualified"])
        self.assertFalse(pause_record(t,10)["qualified"])
