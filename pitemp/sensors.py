"""Read live stats from the Raspberry Pi. Standard library only.

If the Pi sensors aren't there (e.g. running on a Mac to try it out),
DemoSensors produces realistic-looking fake readings instead.
"""
import math
import os
import random
import shutil
import subprocess
import time

THERMAL = "/sys/class/thermal/thermal_zone0/temp"
FREQ = "/sys/devices/system/cpu/cpu0/cpufreq/scaling_cur_freq"

# Bits reported by `vcgencmd get_throttled`
THROTTLE_FLAGS = {
    0: "Under-voltage now",
    1: "CPU speed capped now",
    2: "Throttled now",
    3: "Soft temperature limit now",
    16: "Under-voltage has happened",
    17: "Speed cap has happened",
    18: "Throttling has happened",
    19: "Soft temperature limit has happened",
}


def _read(path):
    with open(path) as f:
        return f.read().strip()


def decode_throttled(value):
    """Turn the throttled bitmask into a list of plain-English messages."""
    return [msg for bit, msg in THROTTLE_FLAGS.items() if value & (1 << bit)]


class PiSensors:
    demo = False

    def __init__(self):
        self._last_cpu = self._cpu_times()
        self._vcgencmd = shutil.which("vcgencmd")

    @staticmethod
    def available():
        return os.path.exists(THERMAL)

    @staticmethod
    def _cpu_times():
        parts = _read("/proc/stat").splitlines()[0].split()[1:]
        nums = [int(p) for p in parts]
        idle = nums[3] + (nums[4] if len(nums) > 4 else 0)
        return idle, sum(nums)

    def cpu_load(self):
        idle, total = self._cpu_times()
        last_idle, last_total = self._last_cpu
        self._last_cpu = (idle, total)
        d_total = total - last_total
        if d_total <= 0:
            return 0.0
        return round(100 * (1 - (idle - last_idle) / d_total), 1)

    def throttled(self):
        if not self._vcgencmd:
            return None
        try:
            out = subprocess.run([self._vcgencmd, "get_throttled"], capture_output=True,
                                 text=True, timeout=2).stdout
            return int(out.strip().split("=")[1], 16)
        except Exception:
            return None

    def read(self):
        temp = int(_read(THERMAL)) / 1000
        try:
            freq = int(_read(FREQ)) // 1000
        except OSError:
            freq = None
        throttled = self.throttled()
        return {
            "temp": round(temp, 1),
            "load": self.cpu_load(),
            "freq_mhz": freq,
            "throttled": throttled,
            "throttle_messages": decode_throttled(throttled) if throttled else [],
            "uptime_s": int(float(_read("/proc/uptime").split()[0])),
            "demo": False,
            "time": time.time(),
        }


class DemoSensors:
    """Fake but believable readings: a gentle wave with the odd busy spike."""
    demo = True

    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.start = time.time()
        self.spike = 0.0

    def read(self, now=None):
        now = time.time() if now is None else now
        t = now - self.start
        if self.rng.random() < 0.04:
            self.spike = self.rng.uniform(10, 25)
        self.spike *= 0.85
        load = max(2.0, min(100.0, 12 + 8 * math.sin(t / 40) + self.spike * 3 + self.rng.uniform(-3, 3)))
        temp = 48 + 6 * math.sin(t / 60) + self.spike + self.rng.uniform(-0.6, 0.6)
        return {
            "temp": round(temp, 1),
            "load": round(load, 1),
            "freq_mhz": 2400 if load > 30 else 1500,
            "throttled": 0,
            "throttle_messages": [],
            "uptime_s": int(t) + 3600,
            "demo": True,
            "time": now,
        }


def get_sensors(force_demo=False):
    if not force_demo and PiSensors.available():
        return PiSensors()
    return DemoSensors()
