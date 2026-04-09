import pandas as pd
import os
import joblib
import matplotlib.pyplot as plt
import numpy as np

from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    confusion_matrix,
    classification_report,
    ConfusionMatrixDisplay
)
from sklearn.preprocessing import StandardScaler
from imblearn.over_sampling import SMOTE

# ===== PATH SETUP =====
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "clean_data.parquet")
MODEL_PATH = os.path.join(BASE_DIR, "model", "ddos_random_forest.pkl")

# ===== LOAD DATA =====
data = pd.read_parquet(DATA_PATH)

X = data.drop("Label", axis=1)
y = data["Label"]

# ===== SCALE =====
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ===== SMOTE =====
smote = SMOTE(random_state=42)
X_res, y_res = smote.fit_resample(X_scaled, y)

# ===== SPLIT =====
X_train, X_test, y_train, y_test = train_test_split(
    X_res, y_res, test_size=0.2, random_state=42
)

# ===== LOAD MODEL =====
model = joblib.load(MODEL_PATH)

# ===== PREDICT =====
y_pred = model.predict(X_test)

# ===== METRICS =====
print("📊 Classification Report:\n")
print(classification_report(y_test, y_pred))

# ===== CONFUSION MATRIX =====
cm = confusion_matrix(y_test, y_pred)
disp = ConfusionMatrixDisplay(confusion_matrix=cm)
disp.plot()
plt.title("DDoS Detection – Confusion Matrix")
plt.show()

# ===== FEATURE IMPORTANCE =====
importances = model.feature_importances_
indices = np.argsort(importances)[-10:]  # top 10 features

plt.figure(figsize=(8, 5))
plt.barh(range(len(indices)), importances[indices])
plt.yticks(range(len(indices)), X.columns[indices])
plt.title("Top 10 Important Features for DDoS Detection")
plt.xlabel("Importance Score")
plt.show()
