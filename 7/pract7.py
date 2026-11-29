from flask import Flask, render_template_string, request
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.naive_bayes import MultinomialNB

app = Flask(__name__)

# Small labeled training dataset for Naive Bayes classification
TRAINING_DATA = [
    ("Win a free iPhone now click the link to claim your prize", "Spam"),
    ("Congratulations you have been selected for a $1000 cash reward", "Spam"),
    ("Urgent verify your bank account password immediately to avoid suspension", "Spam"),
    ("Limited time offer buy one get two free medicines online", "Spam"),
    ("Claim your lottery winnings today reply with bank details", "Spam"),
    ("Exclusive deal 90 percent off luxury watches act fast", "Spam"),
    ("Hey are we still meeting at the library for AI lab practice", "Ham"),
    ("Please find attached the semester project report and code files", "Ham"),
    ("Reminder tomorrow morning lecture is rescheduled to 10 AM", "Ham"),
    ("Can you review my pull request on GitHub when you get time", "Ham"),
    ("Mom asked what time you are coming home this weekend", "Ham"),
    ("Your exam hall ticket has been uploaded on the student portal", "Ham"),
]

texts = [msg for msg, _ in TRAINING_DATA]
labels = [label for _, label in TRAINING_DATA]

vectorizer = CountVectorizer(stop_words="english")
X_train = vectorizer.fit_transform(texts)

nb_model = MultinomialNB(alpha=1.0)
nb_model.fit(X_train, labels)


def classify_message(message):
    vec = vectorizer.transform([message])
    probs = nb_model.predict_proba(vec)[0]
    classes = list(nb_model.classes_)
    prob_map = {cls: round(float(p) * 100, 2) for cls, p in zip(classes, probs)}
    prediction = nb_model.predict(vec)[0]

    # Identify matched vocabulary words from input
    feature_names = vectorizer.get_feature_names_out()
    matched_tokens = [feature_names[idx] for idx in vec.nonzero()[1]]
    return prediction, prob_map, matched_tokens


HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Practical 7 - Naive Bayes Probabilistic Classifier</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f8; padding: 30px; color: #222; }
        .box { max-width: 560px; margin: auto; background: #fff; padding: 24px; border-radius: 8px; border: 1px solid #ddd; }
        h2 { margin-top: 0; font-size: 20px; }
        p { font-size: 14px; color: #555; }
        textarea { width: 100%; height: 90px; padding: 10px; font-size: 14px; border: 1px solid #ccc; border-radius: 5px; box-sizing: border-box; }
        button { margin-top: 12px; padding: 9px 16px; font-size: 14px; background: #0d9488; color: #fff; border: none; border-radius: 5px; cursor: pointer; }
        .result { margin-top: 18px; padding: 14px; border-radius: 6px; background: #f0fdfa; border: 1px solid #99f6e4; font-size: 14px; }
        .spam { background: #fef2f2; border-color: #fecaca; }
        .bar-wrap { background: #e5e7eb; height: 10px; border-radius: 5px; overflow: hidden; margin: 6px 0 12px; }
        .bar { height: 100%; background: #0d9488; }
        .bar.red { background: #dc2626; }
    </style>
</head>
<body>
<div class="box">
    <h2>Practical 7: Naive Bayes Message Classifier</h2>
    <p>Probabilistic inference using Multinomial Naive Bayes (<code>scikit-learn</code>).</p>

    <form method="POST">
        <textarea name="message" placeholder="Type an email or SMS message to classify..." required>{{ message }}</textarea>
        <button type="submit">Run Inference</button>
    </form>

    {% if prediction %}
    <div class="result {{ 'spam' if prediction == 'Spam' else '' }}">
        <strong>Predicted Class: {{ prediction }}</strong><br><br>
        Ham Probability: {{ probs['Ham'] }}%
        <div class="bar-wrap"><div class="bar" style="width: {{ probs['Ham'] }}%;"></div></div>

        Spam Probability: {{ probs['Spam'] }}%
        <div class="bar-wrap"><div class="bar red" style="width: {{ probs['Spam'] }}%;"></div></div>

        <small>Matched Vocabulary Features: {{ tokens | join(', ') if tokens else 'None (prior probabilities used)' }}</small>
    </div>
    {% endif %}
</div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    message = "Urgent! Claim your free cash reward now by verifying your bank account."
    prediction = None
    probs = {}
    tokens = []

    if request.method == "POST":
        message = request.form.get("message", "").strip()
        if message:
            prediction, probs, tokens = classify_message(message)

    return render_template_string(
        HTML,
        message=message,
        prediction=prediction,
        probs=probs,
        tokens=tokens,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5007)