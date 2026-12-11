
from pathlib import Path
import joblib

ROOT = Path(__file__).resolve().parent.parent

files = {
    "Final XGBoost Model": ROOT / "models" / "xgboost_final.pkl",
    "Threshold": ROOT / "models" / "xgboost_threshold.pkl",
    "Imputer": ROOT / "data/polish/processed/imputer.pkl",
    "Scaler": ROOT / "data/polish/processed/scaler.pkl",
    "Feature Columns": ROOT / "data/polish/processed/feature_columns.pkl",
    "Test Data": ROOT / "data/polish/processed/X_test.pkl",
    "Test Labels": ROOT / "data/polish/processed/y_test.pkl",
}

print("\nAPP ARTIFACT VERIFICATION")
print("=" * 45)

for name, path in files.items():
    print(f"{name}: {'FOUND' if path.exists() else 'MISSING'}")

if not all(path.exists() for path in files.values()):
    raise FileNotFoundError(
        "One or more required files are missing. Check the paths."
    )

model = joblib.load(files["Final XGBoost Model"])
threshold = joblib.load(files["Threshold"])
imputer = joblib.load(files["Imputer"])
scaler = joblib.load(files["Scaler"])
features = joblib.load(files["Feature Columns"])
X_test = joblib.load(files["Test Data"])
y_test = joblib.load(files["Test Labels"])

print("\nMODEL DETAILS")
print("=" * 45)
print("Model:", type(model).__name__)
print("Features:", len(features))
print("Model expected features:", model.n_features_in_)
print("Threshold:", threshold)
print("Imputer features:", imputer.n_features_in_)
print("Scaler features:", scaler.n_features_in_)
print("Test data shape:", X_test.shape)
print("Test labels:", len(y_test))

assert len(features) == 64
assert model.n_features_in_ == 64
assert X_test.shape[1] == 64
assert len(y_test) == X_test.shape[0]

print("\nSUCCESS: All artifacts are compatible.")
