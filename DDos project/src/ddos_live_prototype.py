from scapy.all import sniff, IP
import time
from collections import defaultdict
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# ================= SETTINGS =================
WINDOW = 3  # seconds
iface = "\\Device\\NPF_{6877FE05-4A81-4E04-A903-F3B29F67A48D}"  # change if needed

# ================= DATA =================
ip_stats = defaultdict(lambda: {"count": 0})
start_time = time.time()

time_points = []
rate_points = []

# ================= ANALYSIS =================
def analyze():
    global start_time

    total_packets = sum(s["count"] for s in ip_stats.values())
    pkt_rate = total_packets / WINDOW

    timestamp = time.strftime("%H:%M:%S")
    time_points.append(timestamp)
    rate_points.append(pkt_rate)

    print("\nAnalyzing traffic window...")
    print(f"Packets={total_packets} | Rate={pkt_rate:.1f}/s")

    if pkt_rate >= 15:
        print(" DDoS ATTACK DETECTED")
    else:
        print(" Normal Traffic")

    ip_stats.clear()
    start_time = time.time()

# ================= PACKET HANDLER =================
def process_packet(pkt):
    global start_time

    if IP in pkt:
        src = pkt[IP].src
        ip_stats[src]["count"] += 1

    if time.time() - start_time >= WINDOW:
        analyze()

# ================= LIVE GRAPH =================
def update(frame):
    plt.cla()
    plt.plot(rate_points, label="Packet Rate", linewidth=2)

    plt.axhline(y=15, linestyle="--", label="DDoS Threshold")
    plt.axhline(y=5, linestyle=":", label="Normal Threshold")

    plt.title("Live DDoS Detection (Packet Rate)")
    plt.xlabel("Time Window")
    plt.ylabel("Packets / second")
    plt.legend()
    plt.grid(True)

# ================= START =================
print("\n LIVE DDoS DETECTION WITH GRAPH STARTED")
print(" Monitoring live TCP/IP traffic...")
print(" Press Ctrl+C to stop\n")

fig = plt.figure()
ani = FuncAnimation(fig, update, interval=1000)


sniff(
    iface="\\Device\\NPF_{6877FE05-4A81-4E04-A903-F3B29F67A48D}",
    prn=process_packet,
    store=False,
    filter="ip"
)
plt.show()
