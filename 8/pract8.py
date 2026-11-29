from flask import Flask, render_template_string, request
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

app = Flask(__name__)

# Training dataset: (support_ticket_text, priority_label)
TICKET_DATA = [
    ("Server is completely down and production payments are failing urgently", "High Priority"),
    ("Critical security breach detected unauthorized login on admin account", "High Priority"),
    ("Database crashed customers cannot checkout error 500 everywhere", "High Priority"),
    ("Application freezes and loses unsaved work immediately after update", "High Priority"),
    ("Billing overcharged twice need immediate refund before account lock", "High Priority"),
    ("How do I change my profile picture in account settings", "Normal"),
    ("Requesting dark mode theme option in the next release", "Normal"),
    ("Can you share the PDF documentation for the REST API", "Normal"),
    ("Typo found on the about us page footer text", "Normal"),
    ("Thank you for the quick help yesterday everything works fine now", "Normal"),
]

texts = [t for t, _ in TICKET_DATA]
labels = [lbl for _, lbl in TICKET_DATA]

vectorizer = TfidfVectorizer(stop_words="english")
X = vectorizer.fit_transform(texts)

clf = LogisticRegression()
clf.fit(X, labels)


def predict_with_explanation(ticket_text):
    vec = vectorizer.transform([ticket_text])
    pred = clf.predict(vec)[0]
    probs = clf.predict_proba(vec)[0]
    classes = list(clf.classes_)
    confidence = round(max(probs) * 100, 2)

    # Local feature attribution: TF-IDF score * model weight (for High Priority class)
    feature_names = vectorizer.get_feature_names_out()
    high_idx = classes.index("High Priority")
    weights = clf.coef_[high_idx]

    contributions = []
    for idx in vec.nonzero()[1]:
        word = feature_names[idx]
        impact = round(float(vec[0, idx] * weights[idx]), 4)
        contributions.append((word, impact))

    contributions.sort(key=lambda item: abs(item[1]), reverse=True)
    return pred, confidence, contributions


HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Practical 8 - Explainable Ticket Classifier</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f8; padding: 28px; color: #222; }
        .box { max-width: 620px; margin: auto; background: #fff; padding: 24px; border-radius: 8px; border: 1px solid #ddd; }
        h2 { margin-top: 0; font-size: 20px; }
        h3 { font-size: 16px; margin-bottom: 8px; }
        p, li { font-size: 14px; color: #444; line-height: 1.5; }
        textarea { width: 100%; height: 80px; padding: 10px; font-size: 14px; border: 1px solid #ccc; border-radius: 5px; box-sizing: border-box; }
        button { margin-top: 10px; padding: 9px 16px; font-size: 14px; background: #4f46e5; color: #fff; border: none; border-radius: 5px; cursor: pointer; }
        .result { margin-top: 18px; padding: 14px; border-radius: 6px; background: #eef2ff; border: 1px solid #c7d2fe; }
        .high { background: #fef2f2; border-color: #fecaca; }
        table { width: 100%; border-collapse: collapse; margin-top: 10px; font-size: 13px; }
        th, td { border: 1px solid #ddd; padding: 7px 10px; text-align: left; }
        th { background: #f8fafc; }
        .ethics { margin-top: 20px; padding-top: 14px; border-top: 1px solid #e5e7eb; }
    </style>
</head>
<body>
<div class="box">
    <h2>Practical 8: Support Ticket Priority Classifier</h2>
    <p>Mini NLP classifier with token-level explainability and AI ethics considerations.</p>

    <form method="POST">
        <textarea name="ticket" placeholder="Enter a support ticket description..." required>{{ ticket }}</textarea>
        <button type="submit">Classify Ticket</button>
    </form>

    {% if prediction %}
    <div class="result {{ 'high' if prediction == 'High Priority' else '' }}">
        <strong>Prediction: {{ prediction }}</strong> (Confidence: {{ confidence }}%)

        {% if contributions %}
        <table>
            <tr>
                <th>Keyword</th>
                <th>Contribution Score</th>
                <th>Direction</th>
            </tr>
            {% for word, score in contributions %}
            <tr>
                <td><code>{{ word }}</code></td>
                <td>{{ "%+.4f"|format(score) }}</td>
                <td>{{ "Pushes toward High Priority" if score > 0 else "Pushes toward Normal" }}</td>
            </tr>
            {% endfor %}
        </table>
        {% endif %}
    </div>
    {% endif %}

    <div class="ethics">
        <h3>Ethics & Explainability Considerations</h3>
        <ul>
            <li><strong>Transparency (Explainability):</strong> Linear TF-IDF weights expose exact keywords driving each decision rather than acting as a black box.</li>
            <li><strong>Dataset & Language Bias:</strong> Models trained mostly on formal English tickets may misclassify non-native phrasing or regional slang as low priority.</li>
            <li><strong>Human-in-the-Loop & Privacy:</strong> Automated triage should assist—not replace—human review for critical outages, and personal identifiers (emails/IDs) should be masked before logging.</li>
        </ul>
    </div>
</div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    ticket = "Production database crashed and customer payments are failing urgently."
    prediction = None
    confidence = 0
    contributions = []

    if request.method == "POST":
        ticket = request.form.get("ticket", "").strip()
        if ticket:
            prediction, confidence, contributions = predict_with_explanation(ticket)

    return render_template_string(
        HTML,
        ticket=ticket,
        prediction=prediction,
        confidence=confidence,
        contributions=contributions,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5008)