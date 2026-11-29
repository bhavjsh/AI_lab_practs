from flask import Flask, render_template_string, request

app = Flask(__name__)

SCENARIOS = {
    "sussman": {
        "name": "Sussman Anomaly (3 Blocks: A, B, C)",
        "blocks": ["A", "B", "C"],
        "initial": {
            "ON(C, A)", "ONTABLE(A)", "ONTABLE(B)",
            "CLEAR(C)", "CLEAR(B)", "ARMEMPTY"
        },
        "goal": ["ON(A, B)", "ON(B, C)", "ONTABLE(C)"]
    },
    "tower": {
        "name": "Invert 3-Block Tower (C-on-B-on-A -> A-on-B-on-C)",
        "blocks": ["A", "B", "C"],
        "initial": {
            "ON(C, B)", "ON(B, A)", "ONTABLE(A)",
            "CLEAR(C)", "ARMEMPTY"
        },
        "goal": ["ON(A, B)", "ON(B, C)", "ONTABLE(C)"]
    }
}


def get_strips_operators(blocks):
    ops = []
    for x in blocks:
        ops.append({
            "name": f"PICKUP({x})",
            "pre": {f"ONTABLE({x})", f"CLEAR({x})", "ARMEMPTY"},
            "add": {f"HOLDING({x})"},
            "del": {f"ONTABLE({x})", f"CLEAR({x})", "ARMEMPTY"}
        })
        ops.append({
            "name": f"PUTDOWN({x})",
            "pre": {f"HOLDING({x})"},
            "add": {f"ONTABLE({x})", f"CLEAR({x})", "ARMEMPTY"},
            "del": {f"HOLDING({x})"}
        })
        for y in blocks:
            if x != y:
                ops.append({
                    "name": f"UNSTACK({x}, {y})",
                    "pre": {f"ON({x}, {y})", f"CLEAR({x})", "ARMEMPTY"},
                    "add": {f"HOLDING({x})", f"CLEAR({y})"},
                    "del": {f"ON({x}, {y})", f"CLEAR({x})", "ARMEMPTY"}
                })
                ops.append({
                    "name": f"STACK({x}, {y})",
                    "pre": {f"HOLDING({x})", f"CLEAR({y})"},
                    "add": {f"ON({x}, {y})", f"CLEAR({x})", "ARMEMPTY"},
                    "del": {f"HOLDING({x})", f"CLEAR({y})"}
                })
    return ops


def goal_stack_plan(initial_state, goal_list, blocks):
    state = set(initial_state)
    operators = get_strips_operators(blocks)
    # Push compound goal first, then individual sub-goals
    stack = [list(goal_list)] + list(reversed(goal_list))
    plan = []
    steps_limit = 200

    while stack and steps_limit > 0:
        steps_limit -= 1
        top = stack.pop()

        if isinstance(top, list):
            # Re-verify compound goal list; push any unsatisfied sub-goals
            unsatisfied = [g for g in top if g not in state]
            if unsatisfied:
                stack.append(top)
                for g in reversed(unsatisfied):
                    stack.append(g)

        elif isinstance(top, dict):
            # Apply STRIPS operator (Delete list then Add list)
            state = (state - top["del"]) | top["add"]
            plan.append(top)

        elif isinstance(top, str):
            if top in state:
                continue
            # Find STRIPS operator whose Add list achieves sub-goal `top`
            candidates = [op for op in operators if top in op["add"]]
            # Prefer operators with more preconditions already satisfied
            candidates.sort(key=lambda op: len(op["pre"] - state))
            chosen = candidates[0]

            stack.append(chosen)
            pre_list = list(chosen["pre"])
            stack.append(pre_list)
            for p in reversed(pre_list):
                if p not in state:
                    stack.append(p)

    return plan, sorted(state)


def build_stacks(state_predicates, blocks):
    """Convert state predicates into vertical block columns for display."""
    on_map = {}
    table_blocks = []
    for pred in state_predicates:
        if pred.startswith("ONTABLE("):
            table_blocks.append(pred[8:-1])
        elif pred.startswith("ON("):
            a, b = pred[3:-1].split(", ")
            on_map[b] = a

    columns = []
    for base in sorted(table_blocks):
        col = [base]
        curr = base
        while curr in on_map:
            curr = on_map[curr]
            col.append(curr)
        columns.append(list(reversed(col)))  # Top-to-bottom order
    return columns


HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Practical 9 - STRIPS Goal-Stack Planner</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f8; padding: 28px; color: #222; }
        .box { max-width: 650px; margin: auto; background: #fff; padding: 24px; border-radius: 8px; border: 1px solid #ddd; }
        h2 { margin-top: 0; font-size: 20px; }
        p { font-size: 14px; color: #555; }
        form { display: flex; gap: 10px; margin-bottom: 18px; }
        select, button { padding: 8px 12px; font-size: 14px; border-radius: 5px; }
        button { background: #1d4ed8; color: #fff; border: none; cursor: pointer; }
        .states { display: flex; gap: 16px; margin-bottom: 18px; }
        .state-card { flex: 1; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 6px; padding: 12px; }
        .state-card h4 { margin: 0 0 10px; font-size: 14px; color: #334155; }
        .table-surface { display: flex; align-items: flex-end; gap: 14px; min-height: 115px; border-bottom: 4px solid #475569; padding: 8px 12px 0; }
        .col { display: flex; flex-direction: column; gap: 3px; }
        .blk { width: 38px; height: 32px; background: #3b82f6; color: #fff; font-weight: bold; display: flex; align-items: center; justify-content: center; border-radius: 4px; }
        table { width: 100%; border-collapse: collapse; font-size: 13px; margin-top: 10px; }
        th, td { border: 1px solid #ddd; padding: 7px 9px; text-align: left; }
        th { background: #f1f5f9; }
    </style>
</head>
<body>
<div class="box">
    <h2>Practical 9: Blocks World STRIPS Planner</h2>
    <p>Goal-Stack Planning using STRIPS operators (Preconditions, Add &amp; Delete lists).</p>

    <form method="POST">
        <select name="scenario">
            {% for key, sc in scenarios.items() %}
                <option value="{{ key }}" {% if key == selected %}selected{% endif %}>{{ sc.name }}</option>
            {% endfor %}
        </select>
        <button type="submit">Generate Plan</button>
    </form>

    <div class="states">
        <div class="state-card">
            <h4>Initial State</h4>
            <div class="table-surface">
                {% for col in init_stacks %}
                <div class="col">
                    {% for b in col %}<div class="blk">{{ b }}</div>{% endfor %}
                </div>
                {% endfor %}
            </div>
        </div>

        {% if goal_stacks %}
        <div class="state-card">
            <h4>Final State (Goal Reached)</h4>
            <div class="table-surface">
                {% for col in goal_stacks %}
                <div class="col">
                    {% for b in col %}<div class="blk" style="background:#059669;">{{ b }}</div>{% endfor %}
                </div>
                {% endfor %}
            </div>
        </div>
        {% endif %}
    </div>

    {% if plan %}
    <strong>Generated Plan ({{ plan|length }} Steps):</strong>
    <table>
        <tr>
            <th>Step</th>
            <th>STRIPS Action</th>
            <th>Add List (+)</th>
            <th>Delete List (-)</th>
        </tr>
        {% for op in plan %}
        <tr>
            <td>{{ loop.index }}</td>
            <td><code>{{ op.name }}</code></td>
            <td>{{ op.add | sort | join(', ') }}</td>
            <td>{{ op.del | sort | join(', ') }}</td>
        </tr>
        {% endfor %}
    </table>
    {% endif %}
</div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    selected = "sussman"
    plan = []
    goal_stacks = []

    if request.method == "POST":
        selected = request.form.get("scenario", "sussman")

    sc = SCENARIOS[selected]
    init_stacks = build_stacks(sc["initial"], sc["blocks"])

    if request.method == "POST":
        plan, final_state = goal_stack_plan(sc["initial"], sc["goal"], sc["blocks"])
        goal_stacks = build_stacks(final_state, sc["blocks"])

    return render_template_string(
        HTML,
        scenarios=SCENARIOS,
        selected=selected,
        init_stacks=init_stacks,
        goal_stacks=goal_stacks,
        plan=plan,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5009)