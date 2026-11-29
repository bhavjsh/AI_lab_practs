from flask import Flask, render_template_string, request
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.linear_model import Perceptron
from sklearn.metrics import accuracy_score, precision_score, recall_score

app = Flask(__name__)

# Toy Dataset: [Study_Hours_Per_Week, Attendance_Percent, Internal_Marks_Out_Of_30]
# Label: 1 = Pass, 0 = Fail
X_DATA = np.array([
    [14, 92, 26], [12, 88, 24], [15, 95, 28], [10, 82, 21], [11, 85, 22],
    [13, 90, 25], [9,  80, 20], [16, 96, 29], [10, 84, 23], [12, 86, 22],
    [3,  55, 10], [4,  60, 12], [2,  50, 8],  [5,  65, 13], [4,  58, 11],
    [6,  68, 14], [3,  52, 9],  [5,  62, 12], [7,  70, 15], [2,  48, 7],
    [8,  78, 19], [9,  76, 18], [6,  72, 14], [11, 79, 20],
], dtype=float)

Y_DATA = np.array([
    1, 1, 1, 1, 1,
    1, 1, 1, 1, 1,
    0, 0, 0, 0, 0,
    0, 0, 0, 0, 0,
    1, 1, 0, 1,
])

X_train, X_test, y_train, y_test = train_test_split(
    X_DATA, Y_DATA, test_size=0.30, random_state=42, stratify=Y_DATA
)

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

MODELS = {
    "k-Nearest Neighbors (k=3)": KNeighborsClassifier(n_neighbors=3),
    "Decision Tree (max_depth=3)": DecisionTreeClassifier(max_depth=3, random_state=42),
    "Gaussian Naive Bayes": GaussianNB(),
    "Perceptron": Perceptron(max_iter=1000, random_state=42),
}

BENCHMARK_RESULTS = []
for name, model in MODELS.items():
    model.fit(X_train_scaled, y_train)
    preds = model.predict(X_test_scaled)
    BENCHMARK_RESULTS.append({
        "name": name,
        "accuracy": round(accuracy_score(y_test, preds) * 100, 1),
        "precision": round(precision_score(y_test, preds, zero_division=0) * 100, 1),
        "recall": round(recall_score(y_test, preds, zero_division=0) * 100, 1),
    })


HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Practical 12 | Supervised Model Comparison</title>
    <style>
        * { box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }
        body { margin: 0; background: #eef2f6; color: #1e293b; padding: 30px 16px; }
        .container { max-width: 740px; margin: auto; background: #fff; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.06); overflow: hidden; }
        .header { background: #0f172a; color: #f8fafc; padding: 20px 26px; }
        .header h2 { margin: 0; font-size: 19px; font-weight: 600; }
        .header span { font-size: 13px; color: #94a3b8; }
        .body { padding: 24px 26px; }
        .section-title { font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.6px; color: #64748b; margin: 0 0 10px; }
        table { width: 100%; border-collapse: collapse; font-size: 13.5px; margin-bottom: 22px; }
        th, td { border: 1px solid #e2e8f0; padding: 10px 12px; text-align: left; }
        th { background: #f8fafc; color: #334155; }
        .inputs { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-bottom: 14px; }
        label { display: block; font-size: 12.5px; font-weight: 600; color: #475569; margin-bottom: 5px; }
        input { width: 100%; padding: 9px 10px; border: 1px solid #cbd5e1; border-radius: 7px; font-size: 14px; }
        button { width: 100%; padding: 11px; background: #0284c7; color: #fff; border: none; border-radius: 8px; font-size: 14px; font-weight: 600; cursor: pointer; }
        button:hover { background: #0369a1; }
        .pred-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; margin-top: 18px; }
        .pred-card { border: 1px solid #e2e8f0; border-radius: 8px; padding: 11px 14px; background: #f8fafc; display: flex; justify-content: space-between; align-items: center; }
        .model-lbl { font-size: 13px; font-weight: 600; color: #334155; }
        .tag-pass { background: #dcfce7; color: #166534; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; }
        .tag-fail { background: #fee2e2; color: #991b1b; padding: 3px 10px; border-radius: 999px; font-size: 12px; font-weight: 700; }
    </style>
</head>
<body>
<div class="container">
    <div class="header">
        <h2>Practical 12 — ML Classifier Comparison on Toy Dataset</h2>
        <span>k-NN, Decision Tree, Naive Bayes &amp; Perceptron (Student Exam Readiness Dataset)</span>
    </div>

    <div class="body">
        <div class="section-title">Test Split Evaluation Metrics (24 Samples | 70/30 Split)</div>
        <table>
            <tr>
                <th>Classifier</th>
                <th>Accuracy</th>
                <th>Precision</th>
                <th>Recall</th>
            </tr>
            {% for row in results %}
            <tr>
                <td><strong>{{ row.name }}</strong></td>
                <td>{{ row.accuracy }}%</td>
                <td>{{ row.precision }}%</td>
                <td>{{ row.recall }}%</td>
            </tr>
            {% endfor %}
        </table>

        <div class="section-title">Predict Custom Student Sample Across All 4 Models</div>
        <form method="POST">
            <div class="inputs">
                <div>
                    <label for="hours">Study Hours / Week</label>
                    <input type="number" step="0.5" min="0" max="40" name="hours" id="hours" value="{{ hours }}" required>
                </div>
                <div>
                    <label for="att">Attendance (%)</label>
                    <input type="number" step="1" min="0" max="100" name="att" id="att" value="{{ att }}" required>
                </div>
                <div>
                    <label for="marks">Internal Marks (0–30)</label>
                    <input type="number" step="1" min="0" max="30" name="marks" id="marks" value="{{ marks }}" required>
                </div>
            </div>
            <button type="submit">Compare Predictions</button>
        </form>

        {% if predictions %}
        <div class="pred-grid">
            {% for model_name, outcome in predictions.items() %}
            <div class="pred-card">
                <span class="model-lbl">{{ model_name }}</span>
                <span class="{{ 'tag-pass' if outcome == 'Pass' else 'tag-fail' }}">{{ outcome }}</span>
            </div>
            {% endfor %}
        </div>
        {% endif %}
    </div>
</div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    hours = 10.0
    att = 82.0
    marks = 21.0
    predictions = {}

    if request.method == "POST":
        hours = float(request.form.get("hours", 10.0))
        att = float(request.form.get("att", 82.0))
        marks = float(request.form.get("marks", 21.0))

        sample_scaled = scaler.transform([[hours, att, marks]])
        for name, model in MODELS.items():
            pred = int(model.predict(sample_scaled)[0])
            predictions[name] = "Pass" if pred == 1 else "Fail"

    return render_template_string(
        HTML,
        results=BENCHMARK_RESULTS,
        hours=hours,
        att=att,
        marks=marks,
        predictions=predictions,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5012)