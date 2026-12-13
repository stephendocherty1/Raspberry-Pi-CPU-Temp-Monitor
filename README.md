# 🌡️ Pi Temp Monitor

A live CPU temperature dashboard for the Raspberry Pi. It checks the temperature every 2 seconds and shows it on a colour-coded, glowing graph, with CPU load, clock speed and a throttling check.

![Screenshot](docs/screenshot.png)

## Features

- **Live readings every 2 seconds** from the Pi's own sensor
- **Gauge and big readout** that change colour: cool, normal, warm, hot
- **Temperature graph** over 2, 5 or 15 minutes, with warning lines at 60°C and 80°C and the peak marked
- **CPU load bars** underneath, so you can see what caused a spike
- **Min, average, peak, clock speed and uptime**
- **Throttle and under-voltage check** using `vcgencmd get_throttled`
- **Desktop icon** that opens it in its own window
- **No installs needed**: Python standard library only

## Install on the Pi

```bash
cd ~
unzip ~/Downloads/pi-temp-monitor.zip
cd pi-temp-monitor
bash scripts/install.sh
```

Then double-click **Pi Temp Monitor** on the desktop.

## Try it on a Mac (fake data)

```bash
python3 -m pitemp.server --demo
```

Open http://localhost:8003.

## How it works

```mermaid
flowchart LR
  A[/sys/class/thermal<br/>/proc/stat<br/>vcgencmd/] --> B[pitemp/sensors.py]
  B --> C[pitemp/server.py<br/>/api/stats]
  C -->|every 2s| D[index.html<br/>canvas charts]
```

| Temperature | What it means |
|---|---|
| Under 45°C | Cool |
| 45–60°C | Normal |
| 60–80°C | Warm: working hard but fine |
| 80°C+ | Hot: the Pi starts slowing itself down |

## Tests

```bash
python3 -m unittest -v
```

## Licence

MIT
