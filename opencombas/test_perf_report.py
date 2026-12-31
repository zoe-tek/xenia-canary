import unittest

from perf_report import summarize


class ReportTests(unittest.TestCase):
    def test_match(self):
        result = list(summarize([
            "100 i> 01 XSessionLeave",
            "412 i> 01 CH match session deleted after reporting",
            r"3468 F> 01 HostPathDevice::ResolvePath(\mapdata\map\m99_025)",
            "3470 i> 01 CH garage native=true frame=2 lobby=false globe=true",
            "7917 i> 01 XSessionJoin",
            "8000 i> 01 XSessionJoin",
        ]))
        self.assertEqual(len(result), 1)
        self.assertIn("7817 ms", result[0])
        self.assertIn("delete to globe 3056", result[0])

    def test_trial_and_redaction(self):
        result = list(summarize([
            "10 i> 01 XSessionLeave",
            "100 i> 01 CH trial return delay 1 of 2",
            "200 i> 01 CH garage native=true frame=55 lobby=false globe=true",
            "4250 i> 01 XSessionJoin",
            "4300 i> 01 CH http POST private result=0 new_connections=0 total_ms=38.0",
            "4500 i> 01 CH http GET private result=28 new_connections=1 total_ms=220.0",
        ]))
        self.assertEqual(len(result), 2)
        self.assertIn("4150 ms", result[0])
        self.assertNotIn("private", result[1])
        self.assertIn("38.0 ms", result[1])

    def test_partial(self):
        self.assertEqual(list(summarize([
            "0 i> 01 XSessionLeave", "25 i> 01 XSessionJoin", "bad line",
        ])), [])


if __name__ == "__main__":
    unittest.main()
