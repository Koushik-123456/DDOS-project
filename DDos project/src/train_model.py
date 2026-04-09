import pandas as pd
import os
import joblib

from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from imblearn.over_sampling import SMOTE
from sklearn.preprocessing import StandardScaler

# ===== PATH SETUP =====
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(BASE_DIR, "clean_data.parquet")
MODEL_DIR = os.path.join(BASE_DIR, "model")

os.makedirs(MODEL_DIR, exist_ok=True)

# ===== LOAD CLEAN DATA =====
data = pd.read_parquet(DATA_PATH)

print("Loaded cleaned data:", data.shape)

# ===== FEATURES & LABEL =====
X = data.drop("Label", axis=1)
y = data["Label"]

# ===== FEATURE SCALING =====
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# ===== HANDLE IMBALANCE =====
smote = SMOTE(random_state=42)
X_resampled, y_resampled = smote.fit_resample(X_scaled, y)

print("After SMOTE:", pd.Series(y_resampled).value_counts())

# ===== TRAIN / TEST SPLIT =====
X_train, X_test, y_train, y_test = train_test_split(
    X_resampled, y_resampled, test_size=0.2, random_state=42
)

# ===== MODEL TRAINING =====
model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

# ===== SAVE MODEL =====
model_path = os.path.join(MODEL_DIR, "ddos_random_forest.pkl")
joblib.dump(model, model_path)

print("✅ Model trained and saved")

# ===== EVALUATION =====
y_pred = model.predict(X_test)

print("\nConfusion Matrix:")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report:")
print(classification_report(y_test, y_pred))
