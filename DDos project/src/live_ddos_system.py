from scapy.all import sniff, IP, TCP, UDP
import time
import os
import numpy as np
import joblib
from collections import defaultdict
from alerts import send_email_alert, send_telegram_alert

# ===== LOAD MODEL =====
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "model", "ddos_random_forest.pkl")
model = joblib.load(MODEL_PATH)

# ===== SETTINGS =====
WINDOW = 5  # seconds
ip_stats = defaultdict(lambda: {"count": 0, "bytes": 0, "tcp": 0, "udp": 0})
start_time = time.time()

# ===== SEVERITY FUNCTION =====
def get_severity(pkt_rate):
    if pkt_rate < 30:
        return "LOW"
    elif pkt_rate < 80:
        return "MEDIUM"
    else:
        return "HIGH"

# ===== PACKET HANDLER =====
def process_packet(pkt):
    global start_time

    if IP in pkt:
        src = pkt[IP].src
        ip_stats[src]["count"] += 1
        ip_stats[src]["bytes"] += len(pkt)

        if TCP in pkt:
            ip_stats[src]["tcp"] += 1
        elif UDP in pkt:
            ip_stats[src]["udp"] += 1

    if time.time() - start_time >= WINDOW:
        analyze_traffic()
        ip_stats.clear()
        start_time = time.time()

# ===== ANALYSIS =====
def analyze_traffic():
    for ip, stats in ip_stats.items():
        pkt_rate = stats["count"] / WINDOW
        avg_size = stats["bytes"] / max(stats["count"], 1)

        features = np.array([
            stats["count"],
            pkt_rate,
            avg_size,
            stats["tcp"],
            stats["udp"]
        ]).reshape(1, -1)

        # pad features
        if features.shape[1] < model.n_features_in_:
            features = np.hstack(
                (features, np.zeros((1, model.n_features_in_ - features.shape[1])))
            )

        prediction = model.predict(features)[0]

        if prediction == 1 and pkt_rate > 20:
            severity = get_severity(pkt_rate)

            alert_msg = (
                f"🚨 DDoS ATTACK DETECTED\n"
                f"IP: {ip}\n"
                f"Packet Rate: {pkt_rate:.1f} pkt/s\n"
                f"Severity: {severity}"
            )

            print(alert_msg)

            # Alerts only for MEDIUM / HIGH
            if severity in ["MEDIUM", "HIGH"]:
                send_email_alert(
                    subject=f"DDoS Alert ({severity})",
                    message=alert_msg
                )
                send_telegram_alert(alert_msg)

# ===== START =====
print("🚀 Integrated Live DDoS Defense System Started")
sniff(prn=process_packet, store=False)
