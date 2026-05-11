"""
Smart Tank Monitoring System
============================
IoT Masters — Module 4 Activity
Student: Rojas Molina Luis Daniel | ID: 00527441

Hardware:
  - Raspberry Pi Pico W (RP2040 + CYW43439 Wi-Fi)
  - DHT22  → GPIO 14  (temperature & humidity)
  - HC-SR04 TRIG → GPIO 2, ECHO → GPIO 3  (distance / tank level)
  - RGB LED  → GPIO 16 (R), 17 (G), 18 (B)  — PWM, 220 Ω each
  - Alert LED → GPIO 19  (tank-empty warning)
  - Pump LED  → GPIO 20  (pump simulation)
"""

import network, socket, time, dht
from machine import Pin, PWM

# ── Wi-Fi Configuration ─────────────────────────────────────────────────────
SSID     = 'YourNetworkName'
PASSWORD = 'YourPassword'

# ── GPIO Setup ───────────────────────────────────────────────────────────────
dht_sensor  = dht.DHT22(Pin(14))

trig        = Pin(2,  Pin.OUT)
echo        = Pin(3,  Pin.IN)

led_red     = PWM(Pin(16)); led_red.freq(1000)
led_green   = PWM(Pin(17)); led_green.freq(1000)
led_blue    = PWM(Pin(18)); led_blue.freq(1000)

alert_led   = Pin(19, Pin.OUT)   # tank-empty warning  (<10 cm)
pump_led    = Pin(20, Pin.OUT)   # pump relay simulation
onboard_led = Pin(25, Pin.OUT)   # Wi-Fi status indicator

# ── State Variables ──────────────────────────────────────────────────────────
pump_state  = False
temperature = humidity = distance = 0.0
error_msg   = ''

# ── Wi-Fi ────────────────────────────────────────────────────────────────────
def connect_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    wlan.connect(SSID, PASSWORD)
    for _ in range(20):
        if wlan.isconnected():
            break
        time.sleep(0.5)
    if wlan.isconnected():
        onboard_led.value(1)
        return wlan.ifconfig()[0]
    return None

# ── Sensors ──────────────────────────────────────────────────────────────────
def read_dht():
    global temperature, humidity, error_msg
    try:
        dht_sensor.measure()
        temperature = dht_sensor.temperature()
        humidity    = dht_sensor.humidity()
        error_msg   = ''
    except Exception as e:
        error_msg = str(e)

def read_distance():
    global distance
    trig.value(0); time.sleep_us(5)
    trig.value(1); time.sleep_us(10)
    trig.value(0)
    t0 = time.ticks_us()
    while echo.value() == 0:
        if time.ticks_diff(time.ticks_us(), t0) > 30000:
            return
    t1 = time.ticks_us()
    while echo.value() == 1:
        if time.ticks_diff(time.ticks_us(), t1) > 30000:
            return
    t2 = time.ticks_us()
    distance = (time.ticks_diff(t2, t1) * 0.0343) / 2

# ── RGB LED ──────────────────────────────────────────────────────────────────
def set_rgb(r, g, b):
    """Set RGB LED colour (0-255 per channel)."""
    led_red.duty_u16(r * 257)
    led_green.duty_u16(g * 257)
    led_blue.duty_u16(b * 257)

def update_rgb():
    """Colour-code LED based on temperature range."""
    if temperature < 20:
        set_rgb(0, 0, 255)      # Cold     → Blue
    elif temperature <= 30:
        set_rgb(0, 255, 0)      # Moderate → Green
    else:
        set_rgb(255, 0, 0)      # Hot      → Red

# ── Alert LED ────────────────────────────────────────────────────────────────
def update_alert():
    """Activate alert LED when tank level is critically low (<10 cm)."""
    alert_led.value(1 if distance < 10 else 0)

# ── HTML Dashboard ───────────────────────────────────────────────────────────
def web_page():
    pump_btn   = 'Turn OFF' if pump_state else 'Turn ON'
    pump_color = '#27ae60'  if pump_state else '#c0392b'
    alert_txt  = ('<span style="color:red">&#9888; Tank Nearly Empty!</span>'
                  if distance < 10 else
                  '<span style="color:green">&#10003; OK</span>')
    if   temperature < 20:  rgb_label = 'Cold (Blue)'
    elif temperature <= 30: rgb_label = 'Moderate (Green)'
    else:                   rgb_label = 'Hot (Red)'

    return f'''<!DOCTYPE html>
<html><head>
  <title>IoT Tank Monitor</title>
  <meta http-equiv="refresh" content="5">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <style>
    body{{font-family:Arial,sans-serif;background:#f4f4f4;margin:0;padding:20px}}
    .card{{background:#fff;border-radius:10px;padding:20px;margin:10px 0;
           box-shadow:0 2px 6px rgba(0,0,0,.1)}}
    h1{{color:#c0392b;text-align:center}}
    h2{{color:#1f3864}}
    .val{{font-size:2em;font-weight:bold;color:#2c3e50}}
    .btn{{background:{pump_color};color:#fff;border:none;padding:14px 28px;
          font-size:1.1em;border-radius:8px;cursor:pointer;width:100%}}
    table{{width:100%;border-collapse:collapse}}
    td,th{{padding:10px;border:1px solid #ddd;text-align:left}}
    th{{background:#c0392b;color:#fff}}
  </style>
</head><body>
  <h1>IoT Tank Monitoring System</h1>
  <div class="card">
    <h2>Environmental Sensors</h2>
    <table>
      <tr><th>Parameter</th><th>Value</th><th>Status</th></tr>
      <tr><td>Temperature</td>
          <td class="val">{temperature:.1f} &deg;C</td>
          <td>{rgb_label}</td></tr>
      <tr><td>Humidity</td>
          <td class="val">{humidity:.1f} %RH</td>
          <td>&mdash;</td></tr>
      <tr><td>Distance (level)</td>
          <td class="val">{distance:.1f} cm</td>
          <td>{alert_txt}</td></tr>
    </table>
  </div>
  <div class="card">
    <h2>Pump Control</h2>
    <p>Status: <strong>{'ON &#10003;' if pump_state else 'OFF &#10007;'}</strong></p>
    <form action="/pump" method="get">
      <button class="btn" type="submit">{pump_btn} Pump</button>
    </form>
  </div>
</body></html>'''

# ── HTTP Server ───────────────────────────────────────────────────────────────
def run_server(ip):
    global pump_state
    addr   = socket.getaddrinfo(ip, 80)[0][-1]
    server = socket.socket()
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(addr)
    server.listen(1)
    server.setblocking(False)
    last_sensor = time.ticks_ms()
    print(f'Server running at http://{ip}')

    while True:
        # Poll sensors every 5 seconds
        if time.ticks_diff(time.ticks_ms(), last_sensor) >= 5000:
            read_dht()
            read_distance()
            update_rgb()
            update_alert()
            last_sensor = time.ticks_ms()

        # Handle HTTP requests (non-blocking)
        try:
            conn, addr = server.accept()
            req = conn.recv(1024).decode()
            if 'GET /pump' in req:
                pump_state = not pump_state
                pump_led.value(1 if pump_state else 0)
            resp = web_page()
            conn.send('HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n')
            conn.send(resp)
            conn.close()
        except OSError:
            pass  # No pending request — continue loop

# ── Entry Point ───────────────────────────────────────────────────────────────
ip = connect_wifi()
if ip:
    print(f'Connected — IP: {ip}')
    read_dht()
    read_distance()
    update_rgb()
    update_alert()
    run_server(ip)
else:
    print('Wi-Fi failed — check credentials')
    for _ in range(10):
        onboard_led.toggle()
        time.sleep(0.2)
