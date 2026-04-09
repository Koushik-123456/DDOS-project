from scapy.all import sniff, IP, TCP, UDP
import time
import numpy as np
import joblib
import os
from collections import defaultdict

# ===== LOAD MODEL =====
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(BASE_DIR, "model", "ddos_random_forest.pkl")

model = joblib.load(MODEL_PATH)

# ===== TRAFFIC STORAGE =====
WINDOW_SIZE = 5  # seconds
packet_stats = defaultdict(list)

start_time = time.time()

# ===== PACKET HANDLER =====
def process_packet(packet):
    global start_time

    if IP in packet:
        proto = 0
        if TCP in packet:
            proto = 1
        elif UDP in packet:
            proto = 2

        packet_stats["size"].append(len(packet))
        packet_stats["proto"].append(proto)

    # Every WINDOW_SIZE seconds → classify
    if time.time() - start_time >= WINDOW_SIZE:
        classify_traffic()
        packet_stats.clear()
        start_time = time.time()

# ===== FEATURE EXTRACTION + PREDICTION =====
def classify_traffic():
    if len(packet_stats["size"]) == 0:
        return

    pkt_count = len(packet_stats["size"])
    avg_pkt_size = np.mean(packet_stats["size"])
    pkt_rate = pkt_count / WINDOW_SIZE

    tcp_count = packet_stats["proto"].count(1)
    udp_count = packet_stats["proto"].count(2)

    # === FEATURE VECTOR (must be numeric) ===
    features = np.array([
        pkt_count,
        pkt_rate,
        avg_pkt_size,
        tcp_count,
        udp_count
    ]).reshape(1, -1)

    # 🔴 IMPORTANT:
    # Pad feature vector to match model input size
    feature_count = model.n_features_in_
    if features.shape[1] < feature_count:
        padding = np.zeros((1, feature_count - features.shape[1]))
        features = np.hstack((features, padding))

    prediction = model.predict(features)[0]

    if prediction == 1:
        print("🚨 DDoS ATTACK DETECTED 🚨")
    else:
        print("✅ Normal Traffic")

# ===== START SNIFFING =====
print("🚀 Live DDoS Detection Started (Press Ctrl+C to stop)")
sniff(prn=process_packet, store=False)
