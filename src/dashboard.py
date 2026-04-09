from flask import Flask, render_template_string
import time

app = Flask(__name__)

alerts = []

HTML = """
<!doctype html>
<title>DDoS Live Dashboard</title>
<h1>🚨 Live DDoS Detection Dashboard</h1>
<table border="1">
<tr><th>Time</th><th>Source IP</th><th>Status</th></tr>
{% for a in alerts %}
<tr><td>{{a.time}}</td><td>{{a.ip}}</td><td>{{a.status}}</td></tr>
{% endfor %}
</table>
"""

@app.route("/")
def index():
    return render_template_string(HTML, alerts=alerts)

# ===== Function used by detector =====
def add_alert(ip):
    alerts.append({
        "time": time.strftime("%H:%M:%S"),
        "ip": ip,
        "status": "DDoS Detected"
    })

if __name__ == "__main__":
    app.run(debug=True)
