import math
import time

# 3x3 Tic-Tac-Toe Board represented as a 9-element list
EMPTY = "."
AI_MAX = "X"
AI_MIN = "O"

WIN_LINES = [
    (0, 1, 2), (3, 4, 5), (6, 7, 8),  # Rows
    (0, 3, 6), (1, 4, 7), (2, 5, 8),  # Columns
    (0, 4, 8), (2, 4, 6)              # Diagonals
]


def check_winner(board):
    for a, b, c in WIN_LINES:
        if board[a] != EMPTY and board[a] == board[b] == board[c]:
            return board[a]
    if EMPTY not in board:
        return "DRAW"
    return None


def evaluate_terminal(winner, depth):
    if winner == AI_MAX:
        return 10 - depth  # Prefer faster wins
    if winner == AI_MIN:
        return depth - 10  # Delay losses as long as possible
    return 0


class MinimaxAgent:
    def __init__(self, use_alpha_beta=True):
        self.use_alpha_beta = use_alpha_beta
        self.nodes_visited = 0
        self.pruned_branches = 0

    def search(self, board, depth, is_maximizing, alpha=-math.inf, beta=math.inf):
        self.nodes_visited += 1
        winner = check_winner(board)
        if winner is not None:
            return evaluate_terminal(winner, depth)

        if is_maximizing:
            best = -math.inf
            for idx in range(9):
                if board[idx] == EMPTY:
                    board[idx] = AI_MAX
                    score = self.search(board, depth + 1, False, alpha, beta)
                    board[idx] = EMPTY
                    best = max(best, score)
                    if self.use_alpha_beta:
                        alpha = max(alpha, best)
                        if beta <= alpha:
                            self.pruned_branches += 1
                            break
            return best
        else:
            best = math.inf
            for idx in range(9):
                if board[idx] == EMPTY:
                    board[idx] = AI_MIN
                    score = self.search(board, depth + 1, True, alpha, beta)
                    board[idx] = EMPTY
                    best = min(best, score)
                    if self.use_alpha_beta:
                        beta = min(beta, best)
                        if beta <= alpha:
                            self.pruned_branches += 1
                            break
            return best

    def best_move(self, board, player):
        self.nodes_visited = 0
        self.pruned_branches = 0
        is_max = (player == AI_MAX)
        best_val = -math.inf if is_max else math.inf
        chosen_move = -1

        for idx in range(9):
            if board[idx] == EMPTY:
                board[idx] = player
                move_val = self.search(board, 0, not is_max)
                board[idx] = EMPTY

                if (is_max and move_val > best_val) or (not is_max and move_val < best_val):
                    best_val = move_val
                    chosen_move = idx

        return chosen_move, best_val


def print_board(board):
    for r in range(0, 9, 3):
        print("  " + " | ".join(board[r:r + 3]))
        if r < 6:
            print("  ---------")


if __name__ == "__main__":
    # Sample mid-game board state to benchmark Minimax vs Alpha-Beta Pruning
    sample_board = [
        "X", "O", "X",
        ".", "O", ".",
        ".", ".", "."
    ]

    print("=== Practical 4: Minimax vs Alpha-Beta Pruning ===\n")
    print("Benchmark Board Position (Turn: X):")
    print_board(sample_board)
    print()

    for label, ab_flag in [("Plain Minimax", False), ("Alpha-Beta Pruning", True)]:
        agent = MinimaxAgent(use_alpha_beta=ab_flag)
        t0 = time.perf_counter()
        move, score = agent.best_move(sample_board[:], AI_MAX)
        dt = (time.perf_counter() - t0) * 1000
        print(f"{label:<20} -> Best Cell: {move} | Score: {score:+d} | "
              f"Nodes Visited: {agent.nodes_visited:<5} | Pruned: {agent.pruned_branches:<4} | Time: {dt:.2f} ms")

    # Simulate a full optimal game from an empty board using Alpha-Beta Pruning
    print("\n--- Simulated Optimal Match (Alpha-Beta X vs O) ---")
    game_board = [EMPTY] * 9
    ab_agent = MinimaxAgent(use_alpha_beta=True)
    turn = AI_MAX
    move_num = 1

    while check_winner(game_board) is None:
        move, _ = ab_agent.best_move(game_board, turn)
        game_board[move] = turn
        print(f"\nMove {move_num}: Player {turn} -> Cell {move} (Evaluated {ab_agent.nodes_visited} nodes)")
        print_board(game_board)
        turn = AI_MIN if turn == AI_MAX else AI_MAX
        move_num += 1

    outcome = check_winner(game_board)
    print(f"\nGame Over! Result: {'Draw (Optimal Play)' if outcome == 'DRAW' else f'Winner: {outcome}'}")