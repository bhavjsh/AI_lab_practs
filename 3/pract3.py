import heapq
import time

GOAL_STATE = (
    (1, 2, 3),
    (4, 5, 6),
    (7, 8, 0)
)

# Precompute target (row, col) coordinates for each tile (1-8)
GOAL_POS = {
    GOAL_STATE[r][c]: (r, c)
    for r in range(3)
    for c in range(3)
    if GOAL_STATE[r][c] != 0
}


def h_misplaced_tiles(state):
    """Heuristic 1: Count of tiles not in their goal position (excluding blank 0)."""
    count = 0
    for r in range(3):
        for c in range(3):
            val = state[r][c]
            if val != 0 and val != GOAL_STATE[r][c]:
                count += 1
    return count


def h_manhattan_distance(state):
    """Heuristic 2: Sum of vertical and horizontal distances of each tile to its goal."""
    dist = 0
    for r in range(3):
        for c in range(3):
            val = state[r][c]
            if val != 0:
                gr, gc = GOAL_POS[val]
                dist += abs(r - gr) + abs(c - gc)
    return dist


def find_blank(state):
    for r in range(3):
        for c in range(3):
            if state[r][c] == 0:
                return r, c
    return -1, -1


def get_next_states(state):
    r, c = find_blank(state)
    moves = [(-1, 0, "Up"), (1, 0, "Down"), (0, -1, "Left"), (0, 1, "Right")]
    neighbors = []

    for dr, dc, action in moves:
        nr, nc = r + dr, c + dc
        if 0 <= nr < 3 and 0 <= nc < 3:
            grid = [list(row) for row in state]
            grid[r][c], grid[nr][nc] = grid[nr][nc], grid[r][c]
            neighbors.append((tuple(tuple(row) for row in grid), action))
    return neighbors


def a_star_8_puzzle(start_state, heuristic_fn):
    start_time = time.perf_counter()
    # Priority queue items: (f_score, tie_breaker, g_score, state, path_of_states, actions)
    tie = 0
    open_heap = [(heuristic_fn(start_state), tie, 0, start_state, [start_state], [])]
    best_g = {start_state: 0}
    nodes_expanded = 0
    max_frontier = 1

    while open_heap:
        max_frontier = max(max_frontier, len(open_heap))
        f, _, g, current, state_path, actions = heapq.heappop(open_heap)

        if g > best_g.get(current, float("inf")):
            continue

        nodes_expanded += 1
        if current == GOAL_STATE:
            elapsed_ms = (time.perf_counter() - start_time) * 1000
            return {
                "solved": True,
                "moves": actions,
                "states": state_path,
                "depth": g,
                "expanded": nodes_expanded,
                "max_frontier": max_frontier,
                "time_ms": elapsed_ms,
            }

        for nxt_state, action in get_next_states(current):
            tentative_g = g + 1
            if tentative_g < best_g.get(nxt_state, float("inf")):
                best_g[nxt_state] = tentative_g
                tie += 1
                f_score = tentative_g + heuristic_fn(nxt_state)
                heapq.heappush(
                    open_heap,
                    (f_score, tie, tentative_g, nxt_state, state_path + [nxt_state], actions + [action])
                )

    return {"solved": False}


def print_board(state):
    for row in state:
        print("  " + " ".join("_" if x == 0 else str(x) for x in row))


if __name__ == "__main__":
    # Solvable 8-puzzle start configuration (optimal solution = 14 moves)
    initial_board = (
        (2, 8, 3),
        (1, 6, 4),
        (7, 0, 5)
    )
    # Use standard 1-8 goal with blank at bottom-right
    initial_board = (
        (1, 2, 3),
        (5, 6, 0),
        (7, 8, 4)
    )
    # Harder solvable board (12 steps) for clearer heuristic contrast
    initial_board = (
        (2, 8, 3),
        (1, 6, 4),
        (0, 7, 5)
    )
    # Standard goal (1..8, 0) solvable instance (14 steps):
    initial_board = (
        (4, 1, 3),
        (7, 2, 5),
        (0, 8, 6)
    )

    print("=== 8-Puzzle A* Search: Heuristic Evaluation ===")
    print("Initial State:")
    print_board(initial_board)
    print("\nGoal State:")
    print_board(GOAL_STATE)

    res_misplaced = a_star_8_puzzle(initial_board, h_misplaced_tiles)
    res_manhattan = a_star_8_puzzle(initial_board, h_manhattan_distance)

    print("\n--- Performance Comparison ---")
    print(f"{'Heuristic':<22} | {'Moves':<6} | {'Nodes Expanded':<15} | {'Max Queue':<10} | {'Time (ms)'}")
    print("-" * 74)
    for label, res in [("Misplaced Tiles (h1)", res_misplaced), ("Manhattan Dist (h2)", res_manhattan)]:
        print(f"{label:<22} | {res['depth']:<6} | {res['expanded']:<15} | {res['max_frontier']:<10} | {res['time_ms']:.3f}")

    print(f"\nOptimal Move Sequence ({res_manhattan['depth']} steps): {' -> '.join(res_manhattan['moves'])}")
    print("\nStep-by-Step Solution Path:")
    for step_idx, board in enumerate(res_manhattan["states"]):
        tag = "Start" if step_idx == 0 else f"Step {step_idx} ({res_manhattan['moves'][step_idx - 1]})"
        print(f"\n[{tag}]")
        print_board(board)