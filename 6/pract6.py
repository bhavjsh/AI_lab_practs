from flask import Flask, render_template_string, request

app = Flask(__name__)


def is_safe(board, row, col):
    # Check column and both upper diagonals for conflicts
    for prev_row in range(row):
        prev_col = board[prev_row]
        if prev_col == col or abs(prev_col - col) == abs(prev_row - row):
            return False
    return True


def solve_n_queens(n=8, fixed_col=0):
    board = [-1] * n
    board[0] = fixed_col  # Place first queen in user-selected column
    stats = {"backtracks": 0}

    def backtrack(row):
        if row == n:
            return True

        for col in range(n):
            if is_safe(board, row, col):
                board[row] = col
                if backtrack(row + 1):
                    return True
                board[row] = -1
                stats["backtracks"] += 1

        return False

    solved = backtrack(1)
    return solved, board, stats["backtracks"]


HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Practical 6 - N-Queens CSP</title>
    <style>
        body { font-family: Arial, sans-serif; background: #f4f6f8; padding: 30px; color: #222; }
        .box { max-width: 480px; margin: auto; background: #fff; padding: 24px; border-radius: 8px; border: 1px solid #ddd; }
        h2 { margin-top: 0; font-size: 20px; }
        p { font-size: 14px; color: #555; }
        form { display: flex; gap: 10px; margin-bottom: 18px; align-items: center; }
        select, button { padding: 8px 12px; font-size: 14px; border-radius: 5px; }
        button { background: #2563eb; color: #fff; border: none; cursor: pointer; }
        table { border-collapse: collapse; margin: 0 auto; border: 2px solid #333; }
        td { width: 44px; height: 44px; text-align: center; font-size: 24px; }
        .light { background: #f0d9b5; }
        .dark { background: #b58863; }
        .info { margin-top: 15px; padding: 10px; background: #eef2ff; border-radius: 5px; font-size: 13px; }
    </style>
</head>
<body>
<div class="box">
    <h2>Practical 6: 8-Queens Problem (CSP)</h2>
    <p>Backtracking search with row, column, and diagonal consistency checks.</p>

    <form method="POST">
        <label for="col">Row 1 Queen Column:</label>
        <select name="col" id="col">
            {% for i in range(8) %}
                <option value="{{ i }}" {% if i == selected_col %}selected{% endif %}>Col {{ i + 1 }}</option>
            {% endfor %}
        </select>
        <button type="submit">Solve</button>
    </form>

    <table>
        {% for r in range(8) %}
        <tr>
            {% for c in range(8) %}
                <td class="{{ 'light' if (r + c) % 2 == 0 else 'dark' }}">
                    {% if solution and solution[r] == c %}&#9819;{% endif %}
                </td>
            {% endfor %}
        </tr>
        {% endfor %}
    </table>

    {% if solution %}
    <div class="info">
        <strong>Solved!</strong> Backtracks: {{ backtracks }} <br>
        Positions (Row:Col): {% for c in solution %}R{{ loop.index }}:C{{ c + 1 }}{% if not loop.last %}, {% endif %}{% endfor %}
    </div>
    {% endif %}
</div>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    selected_col = 0
    solution = None
    backtracks = 0

    if request.method == "POST":
        selected_col = int(request.form.get("col", 0))
        solved, board, backtracks = solve_n_queens(8, selected_col)
        if solved:
            solution = board

    return render_template_string(
        HTML,
        selected_col=selected_col,
        solution=solution,
        backtracks=backtracks,
    )


if __name__ == "__main__":
    app.run(debug=True, port=5006)