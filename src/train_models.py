
"""
STEP 2: BASELINE BENCHMARK AND MODEL TRAINING

Project: AI-Driven Early Warning System for Corporate Bankruptcy Prediction

Models:
1. Dummy Classifier - Baseline benchmark
2. Logistic Regression
3. Random Forest
4. XGBoost

Objective:
Compare simple baseline performance with machine learning models
and identify which model detects bankrupt companies better.

Important:
- Models learn only from training data.
- Test data is used only for final evaluation.
- Class imbalance is handled using class weights or scale_pos_weight.
- We compare Precision, Recall, F1, ROC-AUC and PR-AUC.
"""

from pathlib import Path
import pandas as pd
import joblib

from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix
)

from xgboost import XGBClassifier


# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_DIR / "data" / "polish" / "processed"
MODEL_DIR = PROJECT_DIR / "models"
REPORT_DIR = PROJECT_DIR / "reports"

MODEL_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD PREPARED TRAINING AND TESTING DATA
# --------------------------------------------------

print("\nSTEP 1: Loading prepared data...")

X_train = joblib.load(DATA_DIR / "X_train.pkl")
X_test = joblib.load(DATA_DIR / "X_test.pkl")

y_train = joblib.load(DATA_DIR / "y_train.pkl")
y_test = joblib.load(DATA_DIR / "y_test.pkl")

print("Training records:", len(X_train))
print("Testing records:", len(X_test))
print("Number of features:", X_train.shape[1])


# --------------------------------------------------
# 3. CALCULATE CLASS IMBALANCE RATIO
# --------------------------------------------------

print("\nSTEP 2: Checking class imbalance...")

negative_count = int((y_train == 0).sum())
positive_count = int((y_train == 1).sum())

scale_pos_weight = negative_count / positive_count

print("Non-bankrupt companies:", negative_count)
print("Bankrupt companies:", positive_count)
print("Imbalance ratio:", round(scale_pos_weight, 2))


# --------------------------------------------------
# 4. DEFINE THE FOUR MODELS
# --------------------------------------------------

print("\nSTEP 3: Defining models...")

models = {

    # Baseline: Always predicts the majority class.
    "Dummy Baseline": DummyClassifier(
        strategy="most_frequent"
    ),

    # Logistic Regression: A simple classification model.
    "Logistic Regression": LogisticRegression(
        class_weight="balanced",
        max_iter=2000,
        random_state=42
    ),

    # Random Forest: Combines multiple decision trees.
    "Random Forest": RandomForestClassifier(
        n_estimators=400,
        class_weight="balanced_subsample",
        random_state=42,
        n_jobs=-1
    ),

    # XGBoost: Gradient boosting model.
    "XGBoost": XGBClassifier(
        n_estimators=300,
        max_depth=3,
        learning_rate=0.05,
        subsample=0.8,
        colsample_bytree=0.8,
        scale_pos_weight=scale_pos_weight,
        eval_metric="logloss",
        random_state=42,
        n_jobs=-1
    )
}


# --------------------------------------------------
# 5. TRAIN AND EVALUATE EACH MODEL
# --------------------------------------------------

print("\nSTEP 4: Training and evaluating models...")

results = []

for model_name, model in models.items():

    print("\n" + "=" * 55)
    print("Model:", model_name)
    print("=" * 55)

    # Train the model using training data only.
    model.fit(X_train, y_train)

    # Predict bankruptcy class on unseen test data.
    y_pred = model.predict(X_test)

    # Get predicted probability of bankruptcy (class 1).
    if hasattr(model, "predict_proba"):
        y_probability = model.predict_proba(X_test)[:, 1]
    else:
        raise ValueError(f"{model_name} does not support predict_proba.")

    # Calculate evaluation metrics.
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

    # ROC-AUC measures ranking ability across thresholds.
    roc_auc = roc_auc_score(y_test, y_probability)

    # PR-AUC is especially useful for imbalanced datasets.
    pr_auc = average_precision_score(y_test, y_probability)

    # Confusion matrix shows correct and incorrect predictions.
    tn, fp, fn, tp = confusion_matrix(
        y_test, y_pred, labels=[0, 1]
    ).ravel()

    print("Accuracy:", round(accuracy, 4))
    print("Precision:", round(precision, 4))
    print("Recall:", round(recall, 4))
    print("F1-score:", round(f1, 4))
    print("ROC-AUC:", round(roc_auc, 4))
    print("PR-AUC:", round(pr_auc, 4))

    print("\nConfusion Matrix:")
    print("True Negatives:", tn)
    print("False Positives:", fp)
    print("False Negatives:", fn)
    print("True Positives:", tp)

    # Save the trained model for future application use.
    model_filename = (
        model_name.lower().replace(" ", "_") + ".pkl"
    )

    joblib.dump(model, MODEL_DIR / model_filename)

    # Store metrics for final comparison.
    results.append({
        "Model": model_name,
        "Accuracy": accuracy,
        "Precision": precision,
        "Recall": recall,
        "F1_Score": f1,
        "ROC_AUC": roc_auc,
        "PR_AUC": pr_auc,
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "TP": tp
    })


# --------------------------------------------------
# 6. CREATE MODEL COMPARISON TABLE
# --------------------------------------------------

print("\nSTEP 5: Comparing all models...")

results_df = pd.DataFrame(results)

# Sort models by PR-AUC for an initial comparison.
results_df = results_df.sort_values(
    by="PR_AUC",
    ascending=False
)

print("\nMODEL COMPARISON:")
print(results_df.round(4).to_string(index=False))


# --------------------------------------------------
# 7. SAVE MODEL COMPARISON RESULTS
# --------------------------------------------------

results_path = REPORT_DIR / "model_comparison.csv"

results_df.to_csv(results_path, index=False)

print("\nSaved model comparison:", results_path)

print("\nSaved models:")
for model_name in models:
    filename = model_name.lower().replace(" ", "_") + ".pkl"
    print("-", MODEL_DIR / filename)


# --------------------------------------------------
# 8. FINAL SUMMARY
# --------------------------------------------------

print("\n" + "=" * 55)
print("BASELINE AND MODEL TRAINING COMPLETED")
print("=" * 55)

print("Models trained:", len(models))
print("Evaluation data:", len(X_test))
print("Comparison metric priority: PR-AUC and Recall")

print("\nNext: Detailed model evaluation and model selection.")
