
"""
STEP 4: FINAL XGBOOST MODEL EVALUATION

What are we doing?
Testing our saved XGBoost model on unseen test data.

X = Company financial information (64 attributes)
Y = Actual bankruptcy status
    0 = Non-bankrupt
    1 = Bankrupt

The model predicts bankruptcy probabilities.
We apply the threshold selected in Step 3.

Important:
- We do not retrain the model here.
- We do not change the threshold here.
- Test data is used only for final evaluation.
"""

from pathlib import Path
import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report
)


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data" / "polish" / "processed"
MODEL_DIR = PROJECT_DIR / "models"
REPORT_DIR = PROJECT_DIR / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD SAVED MODEL AND TEST DATA
# --------------------------------------------------

print("\nSTEP 1: Loading saved model and test data...")

model = joblib.load(MODEL_DIR / "xgboost_final.pkl")

threshold = joblib.load(
    MODEL_DIR / "xgboost_threshold.pkl"
)

X_test = joblib.load(DATA_DIR / "X_test.pkl")
y_test = joblib.load(DATA_DIR / "y_test.pkl")

print("Test records:", len(X_test))
print("Financial features:", X_test.shape[1])
print("Selected threshold:", threshold)


# --------------------------------------------------
# 3. PREDICT BANKRUPTCY PROBABILITIES
# --------------------------------------------------

print("\nSTEP 2: Predicting bankruptcy probabilities...")

# Get probability scores for bankruptcy (class 1).
y_probability = model.predict_proba(X_test)[:, 1]

# Apply the threshold selected using validation data.
y_pred = (y_probability >= threshold).astype(int)


# --------------------------------------------------
# 4. CALCULATE PERFORMANCE METRICS
# --------------------------------------------------

print("\nSTEP 3: Calculating performance...")

accuracy = accuracy_score(y_test, y_pred)

precision = precision_score(
    y_test, y_pred, zero_division=0
)

recall = recall_score(
    y_test, y_pred, zero_division=0
)

f1 = f1_score(
    y_test, y_pred, zero_division=0
)

roc_auc = roc_auc_score(y_test, y_probability)

pr_auc = average_precision_score(y_test, y_probability)


# --------------------------------------------------
# 5. CONFUSION MATRIX
# --------------------------------------------------

print("\nSTEP 4: Checking correct and incorrect predictions...")

tn, fp, fn, tp = confusion_matrix(
    y_test, y_pred, labels=[0, 1]
).ravel()

print("\nCONFUSION MATRIX RESULTS")

print("Correctly identified non-bankrupt:", tn)
print("Incorrectly flagged as bankrupt:", fp)
print("Missed bankrupt companies:", fn)
print("Correctly identified bankrupt:", tp)


# --------------------------------------------------
# 6. DISPLAY FINAL RESULTS
# --------------------------------------------------

print("\n" + "=" * 55)
print("FINAL XGBOOST MODEL PERFORMANCE")
print("=" * 55)

print("Accuracy :", round(accuracy, 4))
print("Precision:", round(precision, 4))
print("Recall   :", round(recall, 4))
print("F1-score :", round(f1, 4))
print("ROC-AUC  :", round(roc_auc, 4))
print("PR-AUC   :", round(pr_auc, 4))

print("\nDETAILED CLASSIFICATION REPORT")
print(
    classification_report(
        y_test,
        y_pred,
        target_names=["Non-bankrupt", "Bankrupt"],
        zero_division=0
    )
)


# --------------------------------------------------
# 7. SAVE PREDICTION RESULTS
# --------------------------------------------------

print("\nSTEP 5: Saving test predictions...")

predictions_df = pd.DataFrame({
    "Actual_Status": y_test.to_numpy(),
    "Predicted_Status": y_pred,
    "Bankruptcy_Probability": y_probability,
    "Applied_Threshold": threshold
})

predictions_df.to_csv(
    REPORT_DIR / "final_test_predictions.csv",
    index=False
)


# --------------------------------------------------
# 8. SAVE FINAL METRICS
# --------------------------------------------------

metrics_df = pd.DataFrame([{
    "Model": "XGBoost",
    "Threshold": threshold,
    "Accuracy": accuracy,
    "Precision": precision,
    "Recall": recall,
    "F1_Score": f1,
    "ROC_AUC": roc_auc,
    "PR_AUC": pr_auc,
    "True_Negatives": tn,
    "False_Positives": fp,
    "False_Negatives": fn,
    "True_Positives": tp
}])

metrics_df.to_csv(
    REPORT_DIR / "final_model_metrics.csv",
    index=False
)

print("\nSaved files:")
print("- reports/final_test_predictions.csv")
print("- reports/final_model_metrics.csv")

print("\n" + "=" * 55)
print("FINAL MODEL EVALUATION COMPLETED")
print("=" * 55)
