# 🤖 Employee Promotion Decision System

A complete **full-stack AI system** that predicts employee promotions using a **Decision Tree Classifier** — with a Python/Flask backend and a modern HTML/CSS/JS frontend.

---

## 📁 Project Structure

```
promotion-system/
├── backend/
│   ├── app.py            # Flask REST API
│   ├── train_model.py    # Dataset generation + model training
│   ├── model.pkl         # Saved trained model (auto-generated)
│   ├── model_stats.json  # Evaluation metrics (auto-generated)
│   ├── static/           # Generated chart images
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
└── README.md
```

---

## 🚀 Quick Start

### 1. Install Python dependencies

```bash
cd promotion-system/backend
pip install -r requirements.txt
```

### 2. Train the model

```bash
python train_model.py
```

This generates:
- `model.pkl` – trained Decision Tree
- `model_stats.json` – accuracy, precision, recall, F1
- `static/tree.png` – decision tree visualisation
- `static/feature_importance.png` – feature bar chart

### 3. Start the Flask API

```bash
python app.py
```

Server starts at: **http://localhost:5050**

### 4. Open the frontend

Open `frontend/index.html` in your browser (double-click or use a live-server extension).

---

## 🔌 API Endpoints

| Method | Endpoint              | Description                            |
|--------|-----------------------|----------------------------------------|
| POST   | `/predict`            | Predict promotion + explanation        |
| GET    | `/tree-visual`        | Decision tree as base64 PNG            |
| GET    | `/feature-importance` | Feature importance scores JSON         |
| GET    | `/model-stats`        | Accuracy, Precision, Recall, F1        |
| GET    | `/health`             | API health check                       |

### Example POST /predict

```json
{
  "years_of_experience": 7,
  "performance_rating": 4,
  "training_completed": 1,
  "projects_delivered": 8,
  "attendance_percentage": 90.5,
  "manager_score": 8.2
}
```

Response:
```json
{
  "promoted": 1,
  "label": "Promoted",
  "confidence": 92.3,
  "explanation": "Promoted ✅ — because performance rating is 4 (≥ 4), and delivered 8 projects (≥ 6), ..."
}
```

---

## 🧠 Model Details

- **Algorithm**: `sklearn.tree.DecisionTreeClassifier`
- **max_depth**: 5
- **Dataset**: 250 synthetic employee records
- **Train/Test split**: 80/20
- **Features**: years_of_experience, performance_rating, training_completed, projects_delivered, attendance_percentage, manager_score
- **Target**: promoted (0 = No, 1 = Yes)

---

## 🛠 Tech Stack

| Layer    | Technology                          |
|----------|-------------------------------------|
| Backend  | Python, Flask, scikit-learn, pandas |
| Frontend | HTML5, Vanilla CSS, JavaScript      |
| Charts   | Chart.js (CDN)                      |
| Model IO | joblib                              |
