import pandas as pd
import numpy as np
import os

# ===== PATH SETUP (robust) =====
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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

# ===== LOAD DATA =====
for file in attack_files:
    df = pd.read_parquet(os.path.join(DATASETS_DIR, file))
    df["Label"] = 1   # DDoS attack
    dfs.append(df)

data = pd.concat(dfs, ignore_index=True)

print("Initial shape:", data.shape)

# ===== CLEANING =====
# Replace infinite values
data.replace([np.inf, -np.inf], np.nan, inplace=True)

# Drop rows with missing values
data.dropna(inplace=True)

# Keep only numeric columns
data = data.select_dtypes(include=[np.number])

print("After cleaning shape:", data.shape)

# ===== SAVE CLEAN DATA =====
clean_path = os.path.join(BASE_DIR, "clean_data.parquet")

# ===== CREATE SYNTHETIC BENIGN TRAFFIC =====
benign = data.sample(frac=0.5, random_state=42).copy()

# Reduce packet rates to simulate normal traffic
for col in benign.columns:
    if col != "Label":
        benign[col] = benign[col] * 0.3

benign["Label"] = 0  # Benign traffic

# ===== COMBINE ATTACK + BENIGN =====
data = pd.concat([data, benign], ignore_index=True)

print("After adding benign traffic:")
print(data["Label"].value_counts())


data.to_parquet(clean_path)

print("✅ Clean dataset saved as clean_data.parquet")
