import network
import socket
import time
import dht
from machine import Pin

# ----------- WiFi -----------
ssid = "your_wifi_ssid"
password = "your_wifi_password"

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.config(pm=0xa11140)
wlan.connect(ssid, password)

print("Connecting to WiFi...")
while not wlan.isconnected():
    time.sleep(1)

print("Connected! IP:", wlan.ifconfig()[0])

# ----------- Sensor -----------
sensor = dht.DHT11(Pin(2))   # or use DHT22(Pin(2))


# ----------- HTML PAGE -----------
html = """
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Pico W Sensor Dashboard</title>
<style>
body { background:#111; color:#fff; font-family:Arial; text-align:center; }
.card { background:#222; padding:20px; margin-top:40px; border-radius:12px; display:inline-block; }
h1 { color:#00eaff; }
</style>
</head>
<body>

<h1>Pico W Live Sensor Data</h1>

<div class="card">
    <h2>Temperature: <span id="temp">--</span> °C</h2>
    <h2>Humidity: <span id="humi">--</span> %</h2>
</div>

<script>
function updateData() {
    fetch('/data')
    .then(response => response.json())
    .then(data => {
        document.getElementById('temp').innerText = data.temperature;
        document.getElementById('humi').innerText = data.humidity;
    });
}

setInterval(updateData, 1000);  // refresh every second
updateData();
</script>

</body>
</html>
"""


# ----------- Web Server -----------
addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.bind(addr)
server.listen(1)

print("Web server running at http://" + wlan.ifconfig()[0])


while True:
    conn, addr = server.accept()
    request = conn.recv(1024).decode()

    # ---- JSON API ----
    if "/data" in request:
        try:
            sensor.measure()
            temp = sensor.temperature()
            hum = sensor.humidity()
        except:
            temp = hum = 0

        # Clean JSON (no extra characters)
        response = f'{{"temperature": {temp}, "humidity": {hum}}}'

        conn.send("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\n\r\n")
        conn.send(response)

    # ---- HTML Page ----
    else:
        conn.send("HTTP/1.1 200 OK\r\nContent-Type: text/html\r\n\r\n")
        conn.send(html)

    conn.close()

