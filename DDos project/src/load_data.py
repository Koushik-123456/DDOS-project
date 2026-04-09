import pandas as pd
import os

# 🔹 Get absolute path of project root
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# 🔹 Absolute path to datasets folder
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")

attack_files = [
    "DNS-testing.parquet",
    "LDAP-testing.parquet",
    "LDAP-training.parquet",
    "MSSQL-testing.parquet",
    "MSSQL-training.parquet",
    "NetBIOS-testing.parquet",
    "NetBIOS-training.parquet",
    "NTP-testing.parquet",
    "Portmap-training.parquet",
    "SNMP-testing.parquet",
    "Syn-testing.parquet",
    "Syn-training.parquet",
    "TFTP-testing.parquet",
    "UDP-testing.parquet",
    "UDP-training.parquet",
    "UDPLag-testing.parquet",
    "UDPLag-training.parquet"
]

dfs = []

for file in attack_files:
    full_path = os.path.join(DATASETS_DIR, file)
    print("Loading:", full_path)

    if not os.path.exists(full_path):
        raise FileNotFoundError(f"❌ File not found: {full_path}")

    df = pd.read_parquet(full_path)
    df["Label"] = 1  # DDoS attack
    dfs.append(df)

attack_data = pd.concat(dfs, ignore_index=True)

print("\n✅ ALL PARQUET FILES LOADED SUCCESSFULLY")
print("✅ Total attack samples:", attack_data.shape)
print("✅ Number of features:", attack_data.shape[1])
