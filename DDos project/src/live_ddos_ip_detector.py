from scapy.all import sniff, IP, TCP, UDP
import time
import joblib
import os
import numpy as np
from collections import defaultdict


# ===== LOAD MODEL =====
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "model", "ddos_random_forest.pkl")
model = joblib.load(MODEL_PATH)

WINDOW = 5  # seconds
ip_stats = defaultdict(lambda: {"count": 0, "bytes": 0, "tcp": 0, "udp": 0})
start_time = time.time()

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
        analyze_ips()
        ip_stats.clear()
        start_time = time.time()

def analyze_ips():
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

        # Pad to model feature size
        if features.shape[1] < model.n_features_in_:
            features = np.hstack(
                (features, np.zeros((1, model.n_features_in_ - features.shape[1])))
            )

        pred = model.predict(features)[0]

        if pred == 1 and pkt_rate > 50:
            print(f"🚨 ATTACKER IP DETECTED: {ip} (rate={pkt_rate:.1f})")

print("🚀 Per-IP Live DDoS Detection Started")
sniff(prn=process_packet, store=False)
