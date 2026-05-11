# 🌊 Smart Tank Monitoring System

**IoT Masters — Module 4 Activity**  
**Student:** Rojas Molina Luis Daniel | **ID:** 00527441  
**Career:** Ingeniería en Sistemas Computacionales  
**Date:** 05/10/2026

---

## 📋 Project Overview

An IoT prototype device that **simultaneously monitors temperature, humidity, and liquid tank level** and exposes a **real-time web dashboard** served directly from the device — no cloud required.

### ✅ Requirements Met

| # | Requirement | Implementation |
|---|-------------|----------------|
| 1 | Simultaneous temp, humidity & distance | DHT22 + HC-SR04 polled every 5 s |
| 2 | Real-time data on web server | HTTP server on port 80, auto-refresh 5 s |
| 3 | RGB LED color-coded by temperature | Blue < 20°C · Green 20–30°C · Red > 30°C |
| 4 | Red LED alert when tank critically low | Alert LED ON when distance < 10 cm |
| 5 | Remotely controllable pump simulation | GET /pump toggles pump LED from browser |

---

## 🔧 Hardware

| Component | Purpose | Interface |
|-----------|---------|-----------|
| Raspberry Pi Pico W | MCU + Wi-Fi (CYW43439) | — |
| DHT22 | Temperature & humidity | 1-wire / GPIO 14 |
| HC-SR04 | Distance / tank level | TRIG→GP2, ECHO→GP3 |
| RGB LED (common cathode) | Visual temp indicator | PWM GP16/17/18, 220 Ω |
| Red alert LED | Tank-empty warning | GP19, 220 Ω |
| Pump LED | Pump relay simulation | GP20, 220 Ω |

> ⚠️ **Note:** HC-SR04 outputs 5 V on ECHO. A 1 kΩ + 2 kΩ voltage divider steps it down to 3.3 V before entering GPIO 3.

---

## 📁 Repository Structure

```
iot-tank-monitor/
├── code/
│   ├── main.py          ← MicroPython firmware (flash this to the Pico W)
│   ├── diagram.json     ← Wokwi circuit definition
│   └── wokwi.toml       ← Wokwi simulator config
├── diagrams/
│   ├── circuit.png      ← Circuit schematic (Figure 1)
│   ├── flowchart.png    ← Operational flowchart (Figure 2)
│   ├── blockdiagram.png ← System block diagram (Figure 3)
│   └── dashboard.png    ← Web dashboard screenshot (Figure 4)
├── docs/
│   └── Activity4_DanielRojas.docx  ← Full activity report
└── README.md
```

---

## 🔌 Circuit Diagram

![Circuit Schematic](diagrams/circuit.png)

> Simulate it live on Wokwi — import `diagram.json` and `main.py` into a new Wokwi project with a **Raspberry Pi Pico W** board.

---

## 🔄 Operational Flowchart

![Flowchart](diagrams/flowchart.png)

The system goes through three phases:
1. **Initialization** — GPIO setup, Wi-Fi connect, initial sensor read, HTTP socket open
2. **Main loop (every 5 s)** — Read DHT22 + HC-SR04, update RGB LED, update alert LED
3. **HTTP handler (non-blocking)** — Accept requests, toggle pump on `/pump`, serve HTML dashboard

---

## 🧩 System Block Diagram

![Block Diagram](diagrams/blockdiagram.png)

- **Inputs:** DHT22 (GP14), HC-SR04 (GP2/GP3 + voltage divider), Web browser (HTTP GET)
- **Processing:** Raspberry Pi Pico W running MicroPython, non-blocking loop, CYW43439 Wi-Fi
- **Outputs:** RGB LED (PWM), Alert LED (digital), Pump LED (digital), HTTP dashboard (port 80)

---

## 🌐 Web Dashboard

![Web Dashboard](diagrams/dashboard.png)

Access at `http://<device-ip>` on any browser on the same Wi-Fi network.

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main monitoring dashboard (auto-refresh 5 s) |
| `/pump` | GET | Toggle pump LED ON ↔ OFF |

---

## 🚀 How to Flash

1. Download **Thonny IDE** → [thonny.org](https://thonny.org)
2. Install **MicroPython** on the Pico W via Thonny (Tools → Options → Interpreter → Install MicroPython)
3. Edit `code/main.py` and set your `SSID` and `PASSWORD`
4. Open `main.py` in Thonny and click **Run** (or save as `main.py` on the device for auto-start)
5. Check the serial console for the device IP address
6. Open `http://<ip>` in any browser on the same network

---

## 🧪 Wokwi Simulation

1. Go to [wokwi.com](https://wokwi.com) and create a new **Raspberry Pi Pico W** project
2. Replace `diagram.json` with the file in `code/diagram.json`
3. Replace `main.py` with the file in `code/main.py`
4. Click ▶ to simulate — the serial monitor will show the simulated IP

---

## 📚 References

- Raspberry Pi Foundation. (2023). *Raspberry Pi Pico W Datasheet*. https://datasheets.raspberrypi.com/picow/pico-w-datasheet.pdf  
- Aosong Electronics. (2022). *DHT22 / AM2302 Product Manual*. https://www.sparkfun.com/datasheets/Sensors/Temperature/DHT22.pdf  
- Elecfreaks. (2021). *HC-SR04 Ultrasonic Distance Sensor — User Guide*. https://cdn.sparkfun.com/datasheets/Sensors/Proximity/HCSR04.pdf  
- MicroPython. (2024). *MicroPython documentation for Raspberry Pi Pico*. https://docs.micropython.org/en/latest/  
- Gubbi, J. et al. (2013). Internet of Things (IoT): A vision, architectural elements, and future directions. *Future Generation Computer Systems, 29*(7), 1645–1660.

---

*Activity 4 · IoT Masters · Module 4*
