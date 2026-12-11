
import os
import joblib
import numpy as np
import pandas as pd
import shap
import matplotlib.pyplot as plt

print("STEP 1: Loading final model and test data...")

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

MODEL_PATH = os.path.join(BASE_DIR, "models", "xgboost_final.pkl")
X_TEST_PATH = os.path.join(
    BASE_DIR, "data", "polish", "processed", "X_test.pkl"
)
FEATURE_PATH = os.path.join(
    BASE_DIR, "data", "polish", "processed", "feature_columns.pkl"
)

REPORT_DIR = os.path.join(BASE_DIR, "reports")
os.makedirs(REPORT_DIR, exist_ok=True)

model = joblib.load(MODEL_PATH)
X_test = joblib.load(X_TEST_PATH)
feature_columns = joblib.load(FEATURE_PATH)

X_test = np.asarray(X_test)

print("Test records:", X_test.shape[0])
print("Features:", X_test.shape[1])

if X_test.shape[1] != len(feature_columns):
    raise ValueError("Feature count does not match feature names.")

print("\nSTEP 2: Selecting sample for SHAP analysis...")

sample_size = min(500, len(X_test))
rng = np.random.default_rng(42)
sample_indices = rng.choice(
    len(X_test), size=sample_size, replace=False
)
X_sample = X_test[sample_indices]

print("SHAP sample records:", sample_size)

print("\nSTEP 3: Calculating SHAP values...")

explainer = shap.TreeExplainer(model)
shap_explanation = explainer(X_sample)

shap_values = shap_explanation.values

# Handle different SHAP output formats
if isinstance(shap_values, list):
    shap_values = shap_values[-1]

if shap_values.ndim == 3:
    shap_values = shap_values[:, :, -1]

print("SHAP calculation completed.")
print("SHAP values shape:", shap_values.shape)

print("\nSTEP 4: Calculating feature importance...")

importance = np.abs(shap_values).mean(axis=0)

importance_df = pd.DataFrame({
    "Feature": feature_columns,
    "Mean_Absolute_SHAP": importance
})

importance_df = importance_df.sort_values(
    "Mean_Absolute_SHAP", ascending=False
).reset_index(drop=True)

importance_df.insert(
    0, "Rank", range(1, len(importance_df) + 1)
)

csv_path = os.path.join(
    REPORT_DIR, "shap_feature_importance.csv"
)

importance_df.to_csv(csv_path, index=False)

print("\nTOP 20 IMPORTANT FEATURES")
print(importance_df.head(20).to_string(index=False))

print("\nSaved:", csv_path)

print("\nSTEP 5: Creating SHAP summary plot...")

plt.figure()

shap.summary_plot(
    shap_values,
    X_sample,
    feature_names=feature_columns,
    max_display=20,
    show=False
)

plt.tight_layout()

plot_path = os.path.join(
    REPORT_DIR, "shap_summary.png"
)

plt.savefig(plot_path, dpi=300, bbox_inches="tight")
plt.close()

print("Saved:", plot_path)

print("\nSTEP 6: Generating individual prediction explanation...")

Y_TEST_PATH = os.path.join(
    BASE_DIR, "data", "polish", "processed", "y_test.pkl"
)

y_test = joblib.load(Y_TEST_PATH)

# Current final model threshold
threshold = 0.11

# Find correctly identified bankrupt records
all_probabilities = model.predict_proba(X_test)[:, 1]
all_predictions = (all_probabilities >= threshold).astype(int)

candidate_indices = np.where(
    (np.asarray(y_test) == 1) & (all_predictions == 1)
)[0]

if len(candidate_indices) == 0:
    raise ValueError("No correctly predicted bankrupt record found.")

# Select first correctly predicted bankrupt record
record_index = int(candidate_indices[0])

actual_status = int(np.asarray(y_test)[record_index])
predicted_status = int(all_predictions[record_index])
bankruptcy_probability = float(all_probabilities[record_index])

print("Selected test record index:", record_index)
print("Actual status:", actual_status)
print("Predicted status:", predicted_status)
print("Bankruptcy probability:", round(bankruptcy_probability * 100, 2), "%")

# Calculate SHAP values for this individual record
individual_explanation = explainer(
    X_test[record_index:record_index + 1]
)

# Feature contribution table
individual_values = individual_explanation.values[0]

individual_df = pd.DataFrame({
    "Feature": feature_columns,
    "Feature_Value": X_test[record_index],
    "SHAP_Value": individual_values,
    "Absolute_SHAP": np.abs(individual_values)
})

individual_df = individual_df.sort_values(
    "Absolute_SHAP", ascending=False
).reset_index(drop=True)

individual_df.insert(0, "Rank", range(1, len(individual_df) + 1))

individual_csv = os.path.join(
    REPORT_DIR, "individual_shap_explanation.csv"
)

individual_df.to_csv(individual_csv, index=False)

print("\nTOP 10 CONTRIBUTING FEATURES")
print(individual_df.head(10).to_string(index=False))

# Generate waterfall plot
shap.plots.waterfall(
    individual_explanation[0],
    max_display=15,
    show=False
)

individual_plot = os.path.join(
    REPORT_DIR, "individual_shap_waterfall.png"
)

plt.savefig(individual_plot, dpi=300, bbox_inches="tight")
plt.close()

print("\nSaved:", individual_csv)
print("Saved:", individual_plot)

print("\n========================================")
print("SHAP ANALYSIS COMPLETED")
print("========================================")
