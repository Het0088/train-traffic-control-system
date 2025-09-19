# train_model.py
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix, roc_auc_score, precision_recall_curve, average_precision_score
from imblearn.over_sampling import SMOTE
import joblib

# -------------- config --------------
CSV_PATH = "./train_traffic_dataset.csv"   # put your CSV here
RANDOM_STATE = 42

# -------------- load --------------
df = pd.read_csv(CSV_PATH)

# Use features that generalize (avoid Train_ID if many unique values unless you target-encode)
FEATURES = ["Station", "Arrival_Minutes", "Departure_Minutes", "Track_No", "Priority", "Delay_Minutes"]
TARGET = "Collision_Risk"

X = df[FEATURES]
y = df[TARGET]

# -------------- split --------------
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=RANDOM_STATE, stratify=y)

# -------------- preprocessor --------------
cat_cols = ["Station", "Priority"]
num_cols = ["Arrival_Minutes", "Departure_Minutes", "Track_No", "Delay_Minutes"]

preprocessor = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
    ("num", StandardScaler(), num_cols)
], remainder="drop")

# Fit transform on training data
X_train_t = preprocessor.fit_transform(X_train)
X_test_t = preprocessor.transform(X_test)

# -------------- handle imbalance with SMOTE --------------
sm = SMOTE(random_state=RANDOM_STATE)
X_res, y_res = sm.fit_resample(X_train_t, y_train)

print("Original train class counts:\n", y_train.value_counts())
print("After SMOTE train class counts:\n", pd.Series(y_res).value_counts())

# -------------- train classifier --------------
clf = RandomForestClassifier(n_estimators=200, random_state=RANDOM_STATE, class_weight="balanced")
clf.fit(X_res, y_res)

# -------------- predict & choose threshold --------------
y_scores = clf.predict_proba(X_test_t)[:, 1] # probability for class 1

# compute precision-recall curve and pick threshold maximizing F1
prec, rec, th = precision_recall_curve(y_test, y_scores)
f1 = (2 * prec * rec) / (prec + rec + 1e-12)
best_idx = np.nanargmax(f1)
best_threshold = th[best_idx] if best_idx < len(th) else 0.5
print(f"Best threshold (max F1): {best_threshold:.3f}")

y_pred_thresh = (y_scores >= best_threshold).astype(int)

# -------------- evaluation --------------
print("Classification report (thresholded):")
print(classification_report(y_test, y_pred_thresh, zero_division=0))
print("Confusion matrix:")
print(confusion_matrix(y_test, y_pred_thresh))
print("ROC AUC:", roc_auc_score(y_test, y_scores))
print("Average precision (PR AUC):", average_precision_score(y_test, y_scores))

# -------------- save artifacts --------------
joblib.dump({
    "preprocessor": preprocessor,
    "classifier": clf,
    "threshold": float(best_threshold),
    "features": FEATURES
}, "model_artifacts.joblib")

print("Saved model_artifacts.joblib")
