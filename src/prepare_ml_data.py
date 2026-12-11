
"""
STEP 1: MACHINE LEARNING DATA PREPARATION

Project: AI-Driven Early Warning System for Corporate Bankruptcy Prediction

What this script does:
1. Loads the cleaned Polish 3-year dataset.
2. Separates financial attributes (Attr1-Attr64) and target (class).
3. Splits data into 80% training and 20% testing.
4. Handles missing values using training data statistics.
5. Scales features using training data statistics.
6. Saves prepared datasets and preprocessing objects.

Important:
- We use stratified splitting to preserve the bankruptcy ratio.
- Imputer and scaler are fitted ONLY on training data.
- Test data is transformed using the already-fitted training objects.
  This prevents data leakage.
"""

from pathlib import Path
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler


# --------------------------------------------------
# 1. DEFINE PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = PROJECT_DIR / "data" / "polish" / "processed" / "3year.csv"
OUTPUT_DIR = PROJECT_DIR / "data" / "polish" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD THE CLEANED DATASET
# --------------------------------------------------

print("\nSTEP 1: Loading the 3-year dataset...")

df = pd.read_csv(DATA_PATH)

print("Dataset shape:", df.shape)


# --------------------------------------------------
# 3. VALIDATE THE DATASET COLUMNS
# --------------------------------------------------

feature_columns = [f"Attr{i}" for i in range(1, 65)]

required_columns = feature_columns + ["class"]

missing_columns = [
    col for col in required_columns if col not in df.columns
]

if missing_columns:
    raise ValueError(f"Missing required columns: {missing_columns}")

# Keep only the required 64 features and target.
df = df[required_columns].copy()

# Ensure financial features are numeric.
for col in feature_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# Target must contain only 0 and 1.
df["class"] = pd.to_numeric(df["class"], errors="coerce")

if df["class"].isna().any() or not set(df["class"].unique()).issubset({0, 1}):
    raise ValueError("Target column must contain only 0 and 1.")

df["class"] = df["class"].astype(int)


# --------------------------------------------------
# 4. SEPARATE INPUT FEATURES AND TARGET
# --------------------------------------------------

print("\nSTEP 2: Separating features and target...")

X = df[feature_columns]
y = df["class"]

print("Input features:", X.shape)
print("Target values:", y.shape)

print("\nOriginal class distribution:")
print(y.value_counts().sort_index())


# --------------------------------------------------
# 5. SPLIT INTO TRAINING AND TESTING DATA
# --------------------------------------------------

print("\nSTEP 3: Splitting the dataset...")

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)

print("Training records:", len(X_train))
print("Testing records:", len(X_test))

print("\nTraining class distribution:")
print(y_train.value_counts().sort_index())

print("\nTesting class distribution:")
print(y_test.value_counts().sort_index())


# --------------------------------------------------
# 6. HANDLE MISSING VALUES
# --------------------------------------------------

print("\nSTEP 4: Handling missing values...")

# Calculate median values using training data only.
imputer = SimpleImputer(strategy="median")

X_train_imputed = imputer.fit_transform(X_train)

# Apply the same training medians to test data.
X_test_imputed = imputer.transform(X_test)

print("Missing values after imputation:")
print("Training:", pd.isna(X_train_imputed).sum())
print("Testing:", pd.isna(X_test_imputed).sum())


# --------------------------------------------------
# 7. SCALE THE FEATURES
# --------------------------------------------------

print("\nSTEP 5: Scaling financial features...")

# Fit the scaler only on training data.
scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(X_train_imputed)

# Transform test data using training data scaling parameters.
X_test_scaled = scaler.transform(X_test_imputed)

print("Training data scaled:", X_train_scaled.shape)
print("Testing data scaled:", X_test_scaled.shape)


# --------------------------------------------------
# 8. SAVE PREPARED DATA
# --------------------------------------------------

print("\nSTEP 6: Saving prepared data...")

# Save feature names to maintain column order.
joblib.dump(feature_columns, OUTPUT_DIR / "feature_columns.pkl")

# Save imputer and scaler for future predictions.
joblib.dump(imputer, OUTPUT_DIR / "imputer.pkl")
joblib.dump(scaler, OUTPUT_DIR / "scaler.pkl")

# Save prepared training and testing features.
joblib.dump(X_train_scaled, OUTPUT_DIR / "X_train.pkl")
joblib.dump(X_test_scaled, OUTPUT_DIR / "X_test.pkl")

# Save target values separately.
joblib.dump(y_train, OUTPUT_DIR / "y_train.pkl")
joblib.dump(y_test, OUTPUT_DIR / "y_test.pkl")


# --------------------------------------------------
# 9. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 50)
print("ML DATA PREPARATION COMPLETED")
print("=" * 50)

print("Original records:", len(df))
print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Number of features:", len(feature_columns))

print("\nSaved files:")
print("- feature_columns.pkl")
print("- imputer.pkl")
print("- scaler.pkl")
print("- X_train.pkl")
print("- X_test.pkl")
print("- y_train.pkl")
print("- y_test.pkl")

print("\nNext: Train and compare machine learning models.")
