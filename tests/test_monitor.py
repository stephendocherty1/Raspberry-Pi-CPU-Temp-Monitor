import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

from pitemp.sensors import DemoSensors, decode_throttled
from pitemp.server import make_handler


class SensorTests(unittest.TestCase):
    def test_no_throttling(self):
        self.assertEqual(decode_throttled(0), [])

    def test_undervoltage_now_and_past(self):
        msgs = decode_throttled(0x50005)
        self.assertIn("Under-voltage now", msgs)
        self.assertIn("Under-voltage has happened", msgs)
        self.assertIn("Throttled now", msgs)

    def test_demo_readings_are_believable(self):
        s = DemoSensors(seed=1)
        for i in range(200):
            r = s.read(now=s.start + i * 2)
            self.assertTrue(30 < r["temp"] < 90)
            self.assertTrue(0 <= r["load"] <= 100)
            self.assertTrue(r["demo"])


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(DemoSensors(seed=2)))
        cls.url = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()

    def test_page(self):
        html = urllib.request.urlopen(self.url + "/").read().decode()
        self.assertIn("Raspberry Pi CPU Monitor", html)

    def test_stats(self):
        data = json.loads(urllib.request.urlopen(self.url + "/api/stats").read())
        for key in ("temp", "load", "freq_mhz", "throttled", "uptime_s", "time"):
            self.assertIn(key, data)

    def test_404(self):
        with self.assertRaises(urllib.error.HTTPError) as cm:
            urllib.request.urlopen(self.url + "/nope")
        self.assertEqual(cm.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
