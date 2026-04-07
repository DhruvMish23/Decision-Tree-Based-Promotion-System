"""
train_model.py
--------------
Generates a synthetic employee dataset, performs EDA, trains a Decision Tree
Classifier, and saves the model + metadata to disk.
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")          # non-interactive backend (server safe)
import matplotlib.pyplot as plt
import seaborn as sns
import joblib, os, json

from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.model_selection import train_test_split
from sklearn.metrics import (accuracy_score, precision_score,
                             recall_score, f1_score, confusion_matrix,
                             classification_report)

# ── reproducibility ──────────────────────────────────────────────────────────
np.random.seed(42)
N = 250   # number of synthetic employees

# ─────────────────────────────────────────────────────────────────────────────
# 1.  GENERATE SYNTHETIC DATASET
# ─────────────────────────────────────────────────────────────────────────────
years_exp        = np.random.randint(1, 21, N)
performance      = np.random.randint(1, 6, N)
training_done    = np.random.randint(0, 2, N)          # 0 = No, 1 = Yes
projects         = np.random.randint(1, 16, N)
attendance       = np.round(np.random.uniform(60, 100, N), 1)
manager_score    = np.round(np.random.uniform(1, 10, N), 1)

# Promotion rule (realistic, not purely random):
#   High performers with good attendance + manager support are promoted
promo_score = (
    (performance >= 4).astype(int) * 3 +
    (projects >= 6).astype(int) * 2 +
    (training_done == 1).astype(int) * 1 +
    (attendance >= 85).astype(int) * 2 +
    (manager_score >= 7).astype(int) * 2 +
    (years_exp >= 5).astype(int) * 1
)
# Add noise so the boundary isn't perfect
noise = np.random.normal(0, 1, N)
promoted = ((promo_score + noise) >= 7).astype(int)

df = pd.DataFrame({
    "years_of_experience"   : years_exp,
    "performance_rating"    : performance,
    "training_completed"    : training_done,
    "projects_delivered"    : projects,
    "attendance_percentage" : attendance,
    "manager_score"         : manager_score,
    "promoted"              : promoted
})

print("═" * 60)
print("DATASET OVERVIEW")
print("═" * 60)
print(df.head())
print(f"\nShape: {df.shape}")
print("\nClass distribution:\n", df["promoted"].value_counts())
print("\nDescriptive stats:\n", df.describe())

# ─────────────────────────────────────────────────────────────────────────────
# 2.  EDA  (saved as images – Flask will serve them)
# ─────────────────────────────────────────────────────────────────────────────
os.makedirs("static", exist_ok=True)

# Correlation heatmap
fig, ax = plt.subplots(figsize=(10, 7))
sns.heatmap(df.corr(), annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
ax.set_title("Feature Correlation Heatmap")
fig.tight_layout()
fig.savefig("static/heatmap.png", dpi=150)
plt.close(fig)

# ─────────────────────────────────────────────────────────────────────────────
# 3.  PREPROCESSING + TRAIN/TEST SPLIT
# ─────────────────────────────────────────────────────────────────────────────
FEATURES = ["years_of_experience", "performance_rating", "training_completed",
            "projects_delivered", "attendance_percentage", "manager_score"]
TARGET   = "promoted"

X = df[FEATURES]
y = df[TARGET]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.20, random_state=42, stratify=y
)

print(f"\nTrain size: {len(X_train)} | Test size: {len(X_test)}")

# ─────────────────────────────────────────────────────────────────────────────
# 4.  TRAIN DECISION TREE
# ─────────────────────────────────────────────────────────────────────────────
clf = DecisionTreeClassifier(
    max_depth=5,
    min_samples_split=10,
    min_samples_leaf=5,
    class_weight="balanced",
    random_state=42
)
clf.fit(X_train, y_train)

# ─────────────────────────────────────────────────────────────────────────────
# 5.  EVALUATE
# ─────────────────────────────────────────────────────────────────────────────
y_pred = clf.predict(X_test)

acc = accuracy_score(y_test, y_pred)
prec = precision_score(y_test, y_pred, zero_division=0)
rec  = recall_score(y_test, y_pred, zero_division=0)
f1   = f1_score(y_test, y_pred, zero_division=0)

print("\n" + "═" * 60)
print("MODEL EVALUATION")
print("═" * 60)
print(f"Accuracy  : {acc:.4f}")
print(f"Precision : {prec:.4f}")
print(f"Recall    : {rec:.4f}")
print(f"F1-Score  : {f1:.4f}")
print("\nConfusion Matrix:\n", confusion_matrix(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))

# Persist stats for the API
stats = {
    "accuracy":  round(acc,  4),
    "precision": round(prec, 4),
    "recall":    round(rec,  4),
    "f1_score":  round(f1,   4)
}

# ─────────────────────────────────────────────────────────────────────────────
# 6.  VISUALISE DECISION TREE
# ─────────────────────────────────────────────────────────────────────────────
fig, ax = plt.subplots(figsize=(24, 12))
plot_tree(
    clf,
    feature_names=FEATURES,
    class_names=["Not Promoted", "Promoted"],
    filled=True,
    rounded=True,
    fontsize=9,
    ax=ax
)
ax.set_title("Employee Promotion Decision Tree", fontsize=16, fontweight="bold")
fig.tight_layout()
fig.savefig("static/tree.png", dpi=120, bbox_inches="tight")
plt.close(fig)
print("\nDecision tree image saved → static/tree.png")

# ─────────────────────────────────────────────────────────────────────────────
# 7.  FEATURE IMPORTANCE
# ─────────────────────────────────────────────────────────────────────────────
importances = dict(zip(FEATURES, clf.feature_importances_.round(4).tolist()))

fig, ax = plt.subplots(figsize=(10, 5))
colors = ["#4F8EF7" if v == max(importances.values()) else "#A5C0FA"
          for v in importances.values()]
ax.barh(list(importances.keys()), list(importances.values()), color=colors)
ax.set_xlabel("Importance Score")
ax.set_title("Feature Importances – Decision Tree")
fig.tight_layout()
fig.savefig("static/feature_importance.png", dpi=150)
plt.close(fig)
print("Feature importance chart saved → static/feature_importance.png")

# ─────────────────────────────────────────────────────────────────────────────
# 8.  SAMPLE PREDICTION WITH PLAIN-ENGLISH EXPLANATION
# ─────────────────────────────────────────────────────────────────────────────
sample = pd.DataFrame([{
    "years_of_experience"   : 7,
    "performance_rating"    : 4,
    "training_completed"    : 1,
    "projects_delivered"    : 8,
    "attendance_percentage" : 90.5,
    "manager_score"         : 8.2
}])

pred       = clf.predict(sample)[0]
prob       = clf.predict_proba(sample)[0][pred]
label      = "Yes ✅" if pred == 1 else "No ❌"

print("\n" + "═" * 60)
print("SAMPLE PREDICTION")
print("═" * 60)
print(f"Input   : {sample.to_dict('records')[0]}")
print(f"Decision: Promoted = {label}  (confidence {prob*100:.1f}%)")

reasons = []
s = sample.iloc[0]
if s["performance_rating"] >= 4:
    reasons.append("performance rating is 4 or above")
if s["projects_delivered"] >= 6:
    reasons.append(f"delivered {int(s['projects_delivered'])} projects (≥ 6)")
if s["training_completed"] == 1:
    reasons.append("completed required training")
if s["attendance_percentage"] >= 85:
    reasons.append(f"attendance is {s['attendance_percentage']}% (≥ 85%)")
if s["manager_score"] >= 7:
    reasons.append(f"manager score is {s['manager_score']} (≥ 7)")
if s["years_of_experience"] >= 5:
    reasons.append(f"{int(s['years_of_experience'])} years of experience (≥ 5)")

explanation = "Promoted: " + label + " — because " + ", and ".join(reasons) + "."
print("Explanation:", explanation)

# ─────────────────────────────────────────────────────────────────────────────
# 9.  SAVE MODEL + METADATA
# ─────────────────────────────────────────────────────────────────────────────
joblib.dump(clf, "model.pkl")
with open("model_stats.json", "w") as f:
    json.dump({"stats": stats, "feature_importance": importances}, f, indent=2)

print("\nModel saved → model.pkl")
print("Stats   saved → model_stats.json")
print("All done! ✅")
