"""
app.py
------
Flask REST API for the Employee Promotion Decision System.

Endpoints:
  POST /predict           – predict promotion + confidence + explanation
  GET  /tree-visual       – decision tree as base64 PNG
  GET  /feature-importance – feature importance scores JSON
  GET  /model-stats       – accuracy / precision / recall / F1
"""

import os, json, base64, io
import numpy as np
import pandas as pd
import joblib

from flask import Flask, request, jsonify
from flask_cors import CORS

# ── app setup ─────────────────────────────────────────────────────────────────
app = Flask(__name__, static_folder="static")
CORS(app)   # allow all origins so the frontend can talk to us

# ── load model & metadata ─────────────────────────────────────────────────────
MODEL_PATH = os.path.join(os.path.dirname(__file__), "model.pkl")
STATS_PATH = os.path.join(os.path.dirname(__file__), "model_stats.json")

clf   = joblib.load(MODEL_PATH)
with open(STATS_PATH) as f:
    meta = json.load(f)

FEATURES = [
    "years_of_experience",
    "performance_rating",
    "training_completed",
    "projects_delivered",
    "attendance_percentage",
    "manager_score",
]

# ─────────────────────────────────────────────────────────────────────────────
# HELPER – plain-English explanation
# ─────────────────────────────────────────────────────────────────────────────
def build_explanation(data: dict, promoted: int) -> str:
    """Return a human-readable explanation of why the employee was/wasn't promoted."""
    reasons_for   = []
    reasons_against = []

    yoe  = data.get("years_of_experience", 0)
    perf = data.get("performance_rating", 0)
    trn  = data.get("training_completed", 0)
    proj = data.get("projects_delivered", 0)
    att  = data.get("attendance_percentage", 0)
    mgr  = data.get("manager_score", 0)

    # positive signals
    if perf >= 4:
        reasons_for.append(f"performance rating is {perf} (≥ 4)")
    if proj >= 6:
        reasons_for.append(f"delivered {proj} projects (≥ 6)")
    if trn == 1:
        reasons_for.append("completed required training")
    if att >= 85:
        reasons_for.append(f"attendance is {att}% (≥ 85%)")
    if mgr >= 7:
        reasons_for.append(f"manager score is {mgr} (≥ 7)")
    if yoe >= 5:
        reasons_for.append(f"{yoe} years of experience (≥ 5)")

    # negative signals
    if perf < 4:
        reasons_against.append(f"performance rating is only {perf} (needs ≥ 4)")
    if proj < 6:
        reasons_against.append(f"only {proj} projects delivered (needs ≥ 6)")
    if trn == 0:
        reasons_against.append("training not completed")
    if att < 85:
        reasons_against.append(f"attendance is {att}% (needs ≥ 85%)")
    if mgr < 7:
        reasons_against.append(f"manager score is {mgr} (needs ≥ 7)")
    if yoe < 5:
        reasons_against.append(f"only {yoe} year(s) of experience (needs ≥ 5)")

    if promoted == 1:
        body = " and ".join(reasons_for) if reasons_for else "overall strong profile"
        return f"Promoted ✅ — because {body}."
    else:
        body = " and ".join(reasons_against) if reasons_against else "overall weak profile"
        return f"Not Promoted ❌ — because {body}."


# ─────────────────────────────────────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────────────────────────────────────

@app.route("/predict", methods=["POST"])
def predict():
    """
    Accept JSON with the 6 employee features.
    Returns: promoted (0/1), confidence (%), explanation string.
    """
    data = request.get_json(force=True)

    # Validate all required keys are present
    missing = [f for f in FEATURES if f not in data]
    if missing:
        return jsonify({"error": f"Missing fields: {missing}"}), 400

    # Build input dataframe
    row = pd.DataFrame([{f: data[f] for f in FEATURES}])

    pred     = int(clf.predict(row)[0])
    prob     = clf.predict_proba(row)[0]
    confidence = round(float(prob[pred]) * 100, 2)

    explanation = build_explanation(data, pred)

    return jsonify({
        "promoted":    pred,
        "label":       "Promoted" if pred == 1 else "Not Promoted",
        "confidence":  confidence,
        "explanation": explanation
    })


@app.route("/tree-visual", methods=["GET"])
def tree_visual():
    """Return the decision tree PNG as a base64-encoded string."""
    img_path = os.path.join(os.path.dirname(__file__), "static", "tree.png")
    if not os.path.exists(img_path):
        return jsonify({"error": "Tree image not found. Run train_model.py first."}), 404

    with open(img_path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("utf-8")

    return jsonify({"image": f"data:image/png;base64,{encoded}"})


@app.route("/feature-importance", methods=["GET"])
def feature_importance():
    """Return feature importance scores as JSON."""
    return jsonify(meta["feature_importance"])


@app.route("/model-stats", methods=["GET"])
def model_stats():
    """Return accuracy, precision, recall, and F1-score."""
    return jsonify(meta["stats"])


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "model_loaded": clf is not None})


# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("🚀  Starting Employee Promotion API on http://localhost:5050")
    app.run(debug=True, port=5050)
