import heapq

# 2D Warehouse Grid:
# 'S' = Start, 'G' = Goal, '#' = Wall/Shelf
# '.' = Smooth Floor (cost 1), '~' = Wet/Rough Floor (cost 5)
WAREHOUSE_GRID = [
    ['S', '.', '.', '#', '.', '.', 'G'],
    ['.', '~', '~', '#', '.', '#', '.'],
    ['.', '~', '~', '.', '.', '#', '.'],
    ['.', '.', '.', '#', '.', '.', '.'],
]

MOVES = [(-1, 0, 'Up'), (1, 0, 'Down'), (0, -1, 'Left'), (0, 1, 'Right')]


def find_points(grid):
    start = goal = None
    for r, row in enumerate(grid):
        for c, val in enumerate(row):
            if val == 'S':
                start = (r, c)
            elif val == 'G':
                goal = (r, c)
    return start, goal


def step_cost(grid, r, c):
    return 5 if grid[r][c] == '~' else 1


def path_total_cost(grid, path):
    # Sum terrain costs for every step taken after Start
    return sum(step_cost(grid, r, c) for r, c in path[1:])


def get_neighbors(grid, r, c):
    rows, cols = len(grid), len(grid[0])
    valid = []
    for dr, dc, _ in MOVES:
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != '#':
            valid.append((nr, nc))
    return valid


def search_bfs(grid, start, goal):
    frontier = [(start, [start])]
    visited = {start}
    nodes_explored = 0

    while frontier:
        current, path = frontier.pop(0)  # FIFO Queue
        nodes_explored += 1

        if current == goal:
            return path, nodes_explored

        for nxt in get_neighbors(grid, *current):
            if nxt not in visited:
                visited.add(nxt)
                frontier.append((nxt, path + [nxt]))

    return [], nodes_explored


def search_dfs(grid, start, goal):
    frontier = [(start, [start])]
    visited = set()
    nodes_explored = 0

    while frontier:
        current, path = frontier.pop()  # LIFO Stack
        if current in visited:
            continue
        visited.add(current)
        nodes_explored += 1

        if current == goal:
            return path, nodes_explored

        for nxt in reversed(get_neighbors(grid, *current)):
            if nxt not in visited:
                frontier.append((nxt, path + [nxt]))

    return [], nodes_explored


def search_ucs(grid, start, goal):
    # Priority queue items: (cumulative_cost, current_cell, path_list)
    pq = [(0, start, [start])]
    min_cost = {start: 0}
    nodes_explored = 0

    while pq:
        cost, current, path = heapq.heappop(pq)
        if cost > min_cost.get(current, float('inf')):
            continue
        nodes_explored += 1

        if current == goal:
            return path, cost, nodes_explored

        for nxt in get_neighbors(grid, *current):
            new_cost = cost + step_cost(grid, *nxt)
            if new_cost < min_cost.get(nxt, float('inf')):
                min_cost[nxt] = new_cost
                heapq.heappush(pq, (new_cost, nxt, path + [nxt]))

    return [], float('inf'), nodes_explored


def render_grid_with_path(grid, path):
    path_set = set(path)
    for r, row in enumerate(grid):
        line = []
        for c, cell in enumerate(row):
            if (r, c) in path_set and cell not in ('S', 'G'):
                line.append('*')
            else:
                line.append(cell)
        print("  " + " ".join(line))


if __name__ == "__main__":
    start_pos, goal_pos = find_points(WAREHOUSE_GRID)

    bfs_path, bfs_exp = search_bfs(WAREHOUSE_GRID, start_pos, goal_pos)
    dfs_path, dfs_exp = search_dfs(WAREHOUSE_GRID, start_pos, goal_pos)
    ucs_path, ucs_cost, ucs_exp = search_ucs(WAREHOUSE_GRID, start_pos, goal_pos)

    results = [
        ("BFS (Fewest Steps)", bfs_path, path_total_cost(WAREHOUSE_GRID, bfs_path), bfs_exp),
        ("DFS (Deepest First)", dfs_path, path_total_cost(WAREHOUSE_GRID, dfs_path), dfs_exp),
        ("UCS (Lowest Cost)", ucs_path, ucs_cost, ucs_exp),
    ]

    print("=== Warehouse Robot Navigation: Search Comparison ===\n")
    print(f"{'Algorithm':<22} | {'Steps':<6} | {'Terrain Cost':<13} | {'Nodes Explored'}")
    print("-" * 62)
    for name, path, cost, explored in results:
        print(f"{name:<22} | {len(path)-1:<6} | {cost:<13} | {explored}")

    print("\n--- Visual Path Comparison ('*' = chosen route, '~' = heavy terrain cost 5) ---")
    for name, path, cost, _ in results:
        print(f"\n{name} (Steps: {len(path)-1}, Total Cost: {cost}):")
        render_grid_with_path(WAREHOUSE_GRID, path)