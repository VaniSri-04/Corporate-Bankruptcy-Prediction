"""
CROSS-VALIDATED XGBOOST IMPROVEMENT EXPERIMENT

- Uses training data only (test data is never loaded).
- 5-fold stratified cross-validation (out-of-fold predictions).
- Selects configuration by Precision at Recall >= 80%.
- Selects threshold (0.01 steps) with Recall >= 80%, highest Precision.
- Checks threshold stability fold by fold.
- Backs up the previous model before replacing it.
"""

from pathlib import Path
from datetime import datetime
import shutil

import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import average_precision_score, roc_auc_score

from xgboost import XGBClassifier


MIN_RECALL = 0.80
N_SPLITS = 5
RANDOM_STATE = 42

# --------------------------------------------------
# 1. PATHS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_DIR / "data" / "polish" / "processed"
MODEL_DIR = PROJECT_DIR / "models"
REPORT_DIR = PROJECT_DIR / "reports"

MODEL_DIR.mkdir(exist_ok=True, parents=True)
REPORT_DIR.mkdir(exist_ok=True, parents=True)

# --------------------------------------------------
# 2. LOAD TRAINING DATA ONLY
# --------------------------------------------------

print("\nSTEP 1: Loading training data...")

X_train = joblib.load(DATA_DIR / "X_train.pkl")
y_train = np.asarray(joblib.load(DATA_DIR / "y_train.pkl")).ravel()

X_cv = X_train.to_numpy() if hasattr(X_train, "to_numpy") else np.asarray(X_train)

print("Training records:", len(X_cv))
print("Features:", X_cv.shape[1])
print("Bankrupt companies:", int((y_train == 1).sum()))

# --------------------------------------------------
# 3. CONFIGURATIONS
# scale_pos_weight here is a MULTIPLIER of the class
# imbalance ratio (about 20 in this data).
# --------------------------------------------------

configurations = [
    {"name": "W005_D3", "n_estimators": 400, "max_depth": 3, "learning_rate": 0.04,
     "scale_pos_weight": 0.05, "min_child_weight": 5, "reg_lambda": 5},
    {"name": "W015_D3", "n_estimators": 400, "max_depth": 3, "learning_rate": 0.04,
     "scale_pos_weight": 0.15, "min_child_weight": 5, "reg_lambda": 5},
    {"name": "W025_D3", "n_estimators": 400, "max_depth": 3, "learning_rate": 0.04,
     "scale_pos_weight": 0.25, "min_child_weight": 5, "reg_lambda": 5},
    {"name": "W035_D3", "n_estimators": 450, "max_depth": 3, "learning_rate": 0.04,
     "scale_pos_weight": 0.35, "min_child_weight": 5, "reg_lambda": 5},
    {"name": "W050_D3", "n_estimators": 400, "max_depth": 3, "learning_rate": 0.04,
     "scale_pos_weight": 0.50, "min_child_weight": 5, "reg_lambda": 5},
    {"name": "W075_D3", "n_estimators": 400, "max_depth": 3, "learning_rate": 0.04,
     "scale_pos_weight": 0.75, "min_child_weight": 5, "reg_lambda": 5},
    {"name": "W025_D2", "n_estimators": 450, "max_depth": 2, "learning_rate": 0.04,
     "scale_pos_weight": 0.25, "min_child_weight": 5, "reg_lambda": 5},
    {"name": "W025_D4", "n_estimators": 350, "max_depth": 4, "learning_rate": 0.04,
     "scale_pos_weight": 0.25, "min_child_weight": 5, "reg_lambda": 5},
    {"name": "W025_Strong_Reg", "n_estimators": 450, "max_depth": 3, "learning_rate": 0.04,
     "scale_pos_weight": 0.25, "min_child_weight": 10, "reg_lambda": 10, "reg_alpha": 1},
    {"name": "W025_Gamma", "n_estimators": 400, "max_depth": 3, "learning_rate": 0.04,
     "scale_pos_weight": 0.25, "min_child_weight": 5, "reg_lambda": 5, "gamma": 1},
    {"name": "W050_Strong_Reg", "n_estimators": 450, "max_depth": 3, "learning_rate": 0.04,
     "scale_pos_weight": 0.50, "min_child_weight": 10, "reg_lambda": 10, "reg_alpha": 1},
    {"name": "W035_Conservative", "n_estimators": 500, "max_depth": 2, "learning_rate": 0.03,
     "scale_pos_weight": 0.35, "min_child_weight": 10, "reg_lambda": 10, "reg_alpha": 1},
]


def build_model(config, negative, positive):
    params = config.copy()
    params.pop("name")
    params["scale_pos_weight"] = params["scale_pos_weight"] * negative / positive
    return XGBClassifier(
        **params,
        subsample=0.8,
        colsample_bytree=0.8,
        eval_metric="logloss",
        tree_method="hist",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )


def threshold_table(y_true, probabilities):
    rows = []
    for t in np.round(np.arange(0.01, 0.951, 0.01), 2):
        pred = probabilities >= t
        tp = int(((pred) & (y_true == 1)).sum())
        fp = int(((pred) & (y_true == 0)).sum())
        fn = int(((~pred) & (y_true == 1)).sum())
        tn = int(((~pred) & (y_true == 0)).sum())
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * precision * recall / (precision + recall)
              if (precision + recall) > 0 else 0.0)
        rows.append({
            "Threshold": float(t), "Precision": precision, "Recall": recall,
            "F1_Score": f1, "TN": tn, "FP": fp, "FN": fn, "TP": tp,
            "Total_Alerts": tp + fp,
        })
    return pd.DataFrame(rows)


def pick_threshold(table):
    eligible = table[table["Recall"] >= MIN_RECALL]
    if eligible.empty:
        return None
    return eligible.sort_values(
        by=["Precision", "F1_Score", "Total_Alerts"],
        ascending=[False, False, True],
    ).iloc[0]


# --------------------------------------------------
# 4. CROSS-VALIDATE ALL CONFIGURATIONS
# --------------------------------------------------

print("\nSTEP 2: Cross-validating configurations...")

skf = StratifiedKFold(n_splits=N_SPLITS, shuffle=True, random_state=RANDOM_STATE)
folds = list(skf.split(X_cv, y_train))

fold_id = np.zeros(len(y_train), dtype=int)
for i, (_, valid_idx) in enumerate(folds):
    fold_id[valid_idx] = i

comparison = []
oof_store = {}

for config in configurations:
    name = config["name"]
    print("\nConfiguration:", name)

    oof = np.zeros(len(y_train))
    fold_pr = []

    for train_idx, valid_idx in folds:
        y_fold = y_train[train_idx]
        neg = int((y_fold == 0).sum())
        pos = int((y_fold == 1).sum())

        model = build_model(config, neg, pos)
        model.fit(X_cv[train_idx], y_fold)

        oof[valid_idx] = model.predict_proba(X_cv[valid_idx])[:, 1]
        fold_pr.append(average_precision_score(y_train[valid_idx], oof[valid_idx]))

    table = threshold_table(y_train, oof)
    chosen = pick_threshold(table)

    comparison.append({
        "Configuration": name,
        "Precision_at_Recall80": float(chosen["Precision"]) if chosen is not None else 0.0,
        "Threshold_at_Recall80": float(chosen["Threshold"]) if chosen is not None else np.nan,
        "False_Positives": int(chosen["FP"]) if chosen is not None else -1,
        "PR_AUC": average_precision_score(y_train, oof),
        "PR_AUC_Fold_Std": float(np.std(fold_pr)),
        "ROC_AUC": roc_auc_score(y_train, oof),
    })
    oof_store[name] = oof

    print("Precision at Recall>=80%:", round(comparison[-1]["Precision_at_Recall80"], 4))
    print("PR-AUC:", round(comparison[-1]["PR_AUC"], 4))

# --------------------------------------------------
# 5. SELECT BEST CONFIGURATION
# --------------------------------------------------

print("\nSTEP 3: Selecting best configuration...")

comparison_df = pd.DataFrame(comparison).sort_values(
    by=["Precision_at_Recall80", "PR_AUC"], ascending=False
).reset_index(drop=True)

print("\nCONFIGURATION COMPARISON (cross-validated):")
print(comparison_df.round(4).to_string(index=False))

best_name = comparison_df.iloc[0]["Configuration"]
best_config = next(c for c in configurations if c["name"] == best_name)
best_oof = oof_store[best_name]

print("\nSelected configuration:", best_name)

# --------------------------------------------------
# 6. SELECT THRESHOLD
# --------------------------------------------------

print("\nSTEP 4: Selecting threshold...")

threshold_df = threshold_table(y_train, best_oof)
best_row = pick_threshold(threshold_df)

if best_row is None:
    best_row = threshold_df.sort_values(
        by=["F1_Score", "Precision"], ascending=False
    ).iloc[0]
    selection_reason = "Recall >= 80% not achieved; highest F1 selected."
else:
    selection_reason = ("Highest precision with Recall >= 80%; "
                        "ties by F1 then fewer alerts.")

best_threshold = float(best_row["Threshold"])

print("\nBEST THRESHOLD (cross-validated):")
print("Threshold:", best_threshold)
print("Precision:", round(float(best_row["Precision"]), 4))
print("Recall:", round(float(best_row["Recall"]), 4))
print("F1:", round(float(best_row["F1_Score"]), 4))
print("False Positives:", int(best_row["FP"]))
print("False Negatives:", int(best_row["FN"]))
print("Total Alerts:", int(best_row["Total_Alerts"]))
print("Reason:", selection_reason)

print("\nSTABILITY CHECK (same threshold in each fold):")
for i in range(N_SPLITS):
    mask = fold_id == i
    pred = best_oof[mask] >= best_threshold
    yt = y_train[mask]
    tp = int((pred & (yt == 1)).sum())
    fp = int((pred & (yt == 0)).sum())
    fn = int((~pred & (yt == 1)).sum())
    p = tp / (tp + fp) if (tp + fp) else 0.0
    r = tp / (tp + fn) if (tp + fn) else 0.0
    print(f"Fold {i + 1}: Precision={p:.3f}  Recall={r:.3f}  FP={fp}")

# --------------------------------------------------
# 7. RETRAIN ON ALL TRAINING DATA
# --------------------------------------------------

print("\nSTEP 5: Retraining selected configuration on all training data...")

full_neg = int((y_train == 0).sum())
full_pos = int((y_train == 1).sum())

final_model = build_model(best_config, full_neg, full_pos)
final_model.fit(X_train, y_train)

# --------------------------------------------------
# 8. BACKUP, THEN SAVE
# --------------------------------------------------

print("\nSTEP 6: Backing up previous model...")

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
backup_dir = REPORT_DIR / "model_backups"
backup_dir.mkdir(exist_ok=True)

for filename in ["xgboost_final.pkl", "xgboost_threshold.pkl"]:
    source = MODEL_DIR / filename
    if source.exists():
        destination = backup_dir / f"{source.stem}_{timestamp}{source.suffix}"
        shutil.copy2(source, destination)
        print("Backup created:", destination.name)

print("\nSTEP 7: Saving...")

joblib.dump(final_model, MODEL_DIR / "xgboost_final.pkl")
joblib.dump(best_threshold, MODEL_DIR / "xgboost_threshold.pkl")

comparison_df.to_csv(REPORT_DIR / "model_improvement_comparison.csv", index=False)
threshold_df.to_csv(REPORT_DIR / "threshold_comparison.csv", index=False)

print("\n" + "=" * 60)
print("CROSS-VALIDATED IMPROVEMENT COMPLETED")
print("=" * 60)
print("Selected configuration:", best_name)
print("Selected threshold:", best_threshold)
print("CV Precision:", round(float(best_row["Precision"]), 4))
print("CV Recall:", round(float(best_row["Recall"]), 4))
print("CV F1:", round(float(best_row["F1_Score"]), 4))
print("CV False Positives:", int(best_row["FP"]))
print("\nTest data was not used.")