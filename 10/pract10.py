from flask import Flask, render_template_string, request

app = Flask(__name__)

ROWS, COLS = 4, 4
WALL = (1, 1)
TERMINALS = {
    (0, 3): 1.0,   # Charging Dock (+1.0)
    (1, 3): -1.0,  # Hazard Pit (-1.0)
}

ACTIONS = {
    "U": (-1, 0, "↑"),
    "D": (1, 0, "↓"),
    "L": (0, -1, "←"),
    "R": (0, 1, "→"),
}

PERPENDICULAR = {
    "U": ["L", "R"],
    "D": ["R", "L"],
    "L": ["D", "U"],
    "R": ["U", "D"],
}


def step_target(r, c, action):
    dr, dc, _ = ACTIONS[action]
    nr, nc = r + dr, c + dc
    if 0 <= nr < ROWS and 0 <= nc < COLS and (nr, nc) != WALL:
        return (nr, nc)
    return (r, c)  # Bounce off wall/boundary


def expected_utility(r, c, action, V, step_reward, gamma):
    # 0.8 intended move + 0.1 each perpendicular slip
    transitions = [(0.8, action)] + [(0.1, slip) for slip in PERPENDICULAR[action]]
    total = 0.0
    for prob, act in transitions:
        nr, nc = step_target(r, c, act)
        total += prob * (step_reward + gamma * V[nr][nc])
    return total


def run_value_iteration(gamma=0.9, step_reward=-0.04, theta=1e-4):
    V = [[0.0 for _ in range(COLS)] for _ in range(ROWS)]
    for (tr, tc), val in TERMINALS.items():
        V[tr][tc] = val

    iterations = 0
    while True:
        delta = 0.0
        new_V = [row[:] for row in V]
        for r in range(ROWS):
            for c in range(COLS):
                if (r, c) == WALL or (r, c) in TERMINALS:
                    continue
                best_val = max(
                    expected_utility(r, c, act, V, step_reward, gamma)
                    for act in ACTIONS
                )
                delta = max(delta, abs(best_val - V[r][c]))
                new_V[r][c] = best_val
        V = new_V
        iterations += 1
        if delta < theta or iterations >= 500:
            break

    # Extract greedy optimal policy from converged V(s)
    policy = [["" for _ in range(COLS)] for _ in range(ROWS)]
    for r in range(ROWS):
        for c in range(COLS):
            if (r, c) == WALL:
                policy[r][c] = "WALL"
            elif (r, c) in TERMINALS:
                policy[r][c] = f"{TERMINALS[(r, c)]:+.1f}"
            else:
                best_act = max(
                    ACTIONS.keys(),
                    key=lambda a: expected_utility(r, c, a, V, step_reward, gamma)
                )
                policy[r][c] = ACTIONS[best_act][2]

    return V, policy, iterations


HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Practical 10 - MDP Value Iteration</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f8; padding: 28px; color: #222; }
        .box { max-width: 600px; margin: auto; background: #fff; padding: 24px; border-radius: 8px; border: 1px solid #ddd; }
        h2 { margin-top: 0; font-size: 20px; }
        p { font-size: 14px; color: #555; }
        form { display: flex; gap: 12px; align-items: flex-end; margin-bottom: 18px; flex-wrap: wrap; }
        label { font-size: 13px; display: block; margin-bottom: 4px; color: #333; }
        input { width: 95px; padding: 7px 9px; font-size: 14px; border: 1px solid #ccc; border-radius: 5px; }
        button { padding: 8px 16px; font-size: 14px; background: #0f766e; color: #fff; border: none; border-radius: 5px; cursor: pointer; }
        table { border-collapse: collapse; margin: 12px auto; }
        td { width: 92px; height: 74px; border: 1px solid #cbd5e1; text-align: center; vertical-align: middle; }
        .wall { background: #334155; color: #fff; font-weight: bold; }
        .goal { background: #dcfce7; color: #166534; font-weight: bold; }
        .pit { background: #fee2e2; color: #991b1b; font-weight: bold; }
        .arrow { font-size: 22px; font-weight: bold; color: #0f766e; display: block; }
        .val { font-size: 12px; color: #475569; margin-top: 4px; display: block; }
        .meta { margin-top: 14px; padding: 10px; background: #f0fdfa; border: 1px solid #99f6e4; border-radius: 5px; font-size: 13px; }
    </style>
</head>
<body>
<div class="box">
    <h2>Practical 10: Grid-World Value Iteration (MDP)</h2>
    <p>Computes optimal state utilities V(s) and policy under stochastic transitions (80% forward, 10% left/right slip).</p>

    <form method="POST">
        <div>
            <label for="gamma">Discount (&gamma;)</label>
            <input type="number" step="0.05" min="0.1" max="0.99" name="gamma" id="gamma" value="{{ gamma }}">
        </div>
        <div>
            <label for="reward">Step Reward</label>
            <input type="number" step="0.02" min="-1.0" max="0.0" name="reward" id="reward" value="{{ reward }}">
        </div>
        <button type="submit">Run Value Iteration</button>
    </form>

    <table>
        {% for r in range(4) %}
        <tr>
            {% for c in range(4) %}
                {% if (r, c) == (1, 1) %}
                    <td class="wall">WALL</td>
                {% elif (r, c) == (0, 3) %}
                    <td class="goal">GOAL<span class="val">+1.00</span></td>
                {% elif (r, c) == (1, 3) %}
                    <td class="pit">HAZARD<span class="val">-1.00</span></td>
                {% else %}
                    <td>
                        <span class="arrow">{{ policy[r][c] }}</span>
                        <span class="val">V = {{ "%.3f"|format(V[r][c]) }}</span>
                    </td>
                {% endif %}
            {% endfor %}
        </tr>
        {% endfor %}
    </table>

    <div class="meta">
        <strong>Converged in {{ iterations }} Bellman iterations</strong> (&gamma; = {{ gamma }}, living penalty = {{ reward }}).
    </div>
</div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    gamma = 0.9
    reward = -0.04

    if request.method == "POST":
        gamma = float(request.form.get("gamma", 0.9))
        reward = float(request.form.get("reward", -0.04))

    V, policy, iterations = run_value_iteration(gamma=gamma, step_reward=reward)

    return render_template_string(
        HTML,
        gamma=gamma,
        reward=reward,
        V=V,
        policy=policy,
        iterations=iterations,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5010)