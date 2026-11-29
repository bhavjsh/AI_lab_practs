from flask import Flask, render_template_string, request

app = Flask(__name__)

# Propositional Logic Rules (Premises -> Conclusion)
RULES = [
    ("R1", ["Fever", "Cough"], "RespiratoryInfection"),
    ("R2", ["RespiratoryInfection", "ShortnessOfBreath"], "PneumoniaRisk"),
    ("R3", ["Fever", "BodyAche", "Fatigue"], "ViralFlu"),
    ("R4", ["PneumoniaRisk"], "UrgentHospitalReferral"),
    ("R5", ["ViralFlu"], "HomeRestAndHydration"),
]

SYMPTOMS = [
    ("Fever", "Body temperature > 38°C"),
    ("Cough", "Persistent dry or wet cough"),
    ("ShortnessOfBreath", "Difficulty breathing"),
    ("BodyAche", "Muscle or joint pain"),
    ("Fatigue", "Severe tiredness"),
]


def forward_chain(initial_facts):
    known = set(initial_facts)
    trace = []

    while True:
        added = False
        for rule_id, premises, conclusion in RULES:
            if conclusion not in known and all(p in known for p in premises):
                known.add(conclusion)
                trace.append({
                    "rule": rule_id,
                    "premises": " ∧ ".join(premises),
                    "conclusion": conclusion,
                })
                added = True
        if not added:
            break

    derived = [f for f in known if f not in initial_facts]
    return derived, trace


HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Practical 11 | Propositional Logic Inference</title>
    <style>
        * { box-sizing: border-box; font-family: 'Segoe UI', system-ui, sans-serif; }
        body { margin: 0; background: #eef2f6; color: #1e293b; padding: 32px 16px; }
        .container { max-width: 720px; margin: auto; background: #ffffff; border-radius: 12px; box-shadow: 0 4px 20px rgba(0,0,0,0.06); overflow: hidden; }
        .header { background: #1e293b; color: #f8fafc; padding: 20px 26px; }
        .header h2 { margin: 0; font-size: 19px; font-weight: 600; }
        .header span { font-size: 13px; color: #94a3b8; }
        .body { padding: 24px 26px; }
        .section-title { font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.6px; color: #64748b; margin: 0 0 10px; }
        .rules-grid { display: grid; grid-template-columns: 1fr; gap: 6px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 12px 14px; margin-bottom: 22px; font-size: 13px; }
        .rule-item code { color: #0f172a; font-weight: 600; }
        .badge { display: inline-block; background: #e0e7ff; color: #3730a3; font-weight: 700; font-size: 11px; padding: 2px 7px; border-radius: 4px; margin-right: 6px; }
        .checks { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 18px; }
        .check-card { display: flex; align-items: center; gap: 10px; border: 1px solid #cbd5e1; border-radius: 8px; padding: 10px 12px; cursor: pointer; background: #fff; }
        .check-card:hover { border-color: #2563eb; background: #f8fafc; }
        .check-card input { width: 16px; height: 16px; accent-color: #2563eb; }
        .check-title { font-weight: 600; font-size: 14px; display: block; }
        .check-sub { font-size: 12px; color: #64748b; }
        button { width: 100%; padding: 11px; background: #2563eb; color: #fff; border: none; border-radius: 8px; font-size: 14px; font-weight: 600; cursor: pointer; }
        button:hover { background: #1d4ed8; }
        .output { margin-top: 22px; border-top: 1px solid #e2e8f0; padding-top: 18px; }
        .pills { display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 14px; }
        .pill { background: #dcfce7; color: #166534; border: 1px solid #86efac; padding: 5px 12px; border-radius: 999px; font-size: 13px; font-weight: 600; }
        table { width: 100%; border-collapse: collapse; font-size: 13px; }
        th, td { border: 1px solid #e2e8f0; padding: 9px 12px; text-align: left; }
        th { background: #f1f5f9; color: #334155; }
    </style>
</head>
<body>
<div class="container">
    <div class="header">
        <h2>Practical 11 — Propositional Logic Inference Engine</h2>
        <span>Forward-Chaining Deductive Reasoning on Clinical Triage Rules</span>
    </div>

    <div class="body">
        <div class="section-title">Knowledge Base (Implication Rules)</div>
        <div class="rules-grid">
            {% for rid, premises, conc in rules %}
            <div class="rule-item">
                <span class="badge">{{ rid }}</span>
                <code>{{ premises | join(' ∧ ') }} &rarr; {{ conc }}</code>
            </div>
            {% endfor %}
        </div>

        <form method="POST">
            <div class="section-title">Select Observed Facts (True Atoms)</div>
            <div class="checks">
                {% for atom, desc in symptoms %}
                <label class="check-card">
                    <input type="checkbox" name="facts" value="{{ atom }}" {% if atom in selected_facts %}checked{% endif %}>
                    <div>
                        <span class="check-title">{{ atom }}</span>
                        <span class="check-sub">{{ desc }}</span>
                    </div>
                </label>
                {% endfor %}
            </div>
            <button type="submit">Derive Conclusions</button>
        </form>

        {% if ran %}
        <div class="output">
            <div class="section-title">Derived Logical Conclusions</div>
            {% if derived %}
                <div class="pills">
                    {% for item in derived %}
                        <span class="pill">&#10003; {{ item }}</span>
                    {% endfor %}
                </div>

                <table>
                    <tr>
                        <th>Step</th>
                        <th>Rule Fired</th>
                        <th>Satisfied Premises</th>
                        <th>Derived Fact</th>
                    </tr>
                    {% for step in trace %}
                    <tr>
                        <td>{{ loop.index }}</td>
                        <td><strong>{{ step.rule }}</strong></td>
                        <td><code>{{ step.premises }}</code></td>
                        <td><code>{{ step.conclusion }}</code></td>
                    </tr>
                    {% endfor %}
                </table>
            {% else %}
                <p style="font-size:14px; color:#64748b;">No new conclusions could be inferred from the selected facts.</p>
            {% endif %}
        </div>
        {% endif %}
    </div>
</div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    selected_facts = ["Fever", "Cough", "ShortnessOfBreath"]
    ran = False
    derived = []
    trace = []

    if request.method == "POST":
        selected_facts = request.form.getlist("facts")
        ran = True
        derived, trace = forward_chain(selected_facts)

    return render_template_string(
        HTML,
        rules=RULES,
        symptoms=SYMPTOMS,
        selected_facts=selected_facts,
        ran=ran,
        derived=derived,
        trace=trace,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5011)