def greedy_coins(coins, amount):
    chosen = []
    for coin in sorted(coins, reverse=True):
        while coin > 0 and coin <= amount:
            chosen.append(coin)
            amount = amount - coin
    return chosen


def show_coins(coins, amount):
    result = greedy_coins(coins, amount)
    print("Amount :", amount)
    print("Coins  :", result)
    print("Count  :", len(result))
    print()


def end_time(event):
    return event[2]


def start_time(event):
    return event[1]


def duration(event):
    return event[2] - event[1]


def select_activities(events, rule):
    chosen = []
    last_end = 0
    for name, start, end in sorted(events, key=rule):
        if start >= last_end:
            chosen.append(name)
            last_end = end
    return chosen


def find(grid, letter):
    for row in range(len(grid)):
        for col in range(len(grid[row])):
            if grid[row][col] == letter:
                return (row, col)
    return None


def distance(cell, goal):
    return abs(cell[0] - goal[0]) + abs(cell[1] - goal[1])


def neighbors(grid, cell):
    result = []
    for row_step, col_step in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
        row = cell[0] + row_step
        col = cell[1] + col_step
        if 0 <= row < len(grid) and 0 <= col < len(grid[0]):
            if grid[row][col] != "#":
                result.append((row, col))
    return result


def build_path(came_from, goal):
    if goal not in came_from:
        return []
    path = []
    cell = goal
    while cell is not None:
        path.append(cell)
        cell = came_from[cell]
    path.reverse()
    return path


def search(grid, use_cost):
    start = find(grid, "S")
    goal = find(grid, "E")
    if start is None or goal is None:
        return [], []
    waiting = [start]
    came_from = {start: None}
    cost = {start: 0}
    visited = []

    while len(waiting) > 0:
        best = None
        best_score = None
        for cell in waiting:
            score = distance(cell, goal)
            if use_cost:
                score = score + cost[cell]
            if best is None or score < best_score:
                best = cell
                best_score = score

        waiting.remove(best)
        visited.append(best)
        if best == goal:
            break

        for cell in neighbors(grid, best):
            new_cost = cost[best] + 1
            if cell not in came_from or (use_cost and new_cost < cost[cell]):
                came_from[cell] = best
                cost[cell] = new_cost
                if cell not in waiting:
                    waiting.append(cell)

    return visited, build_path(came_from, goal)


def greedy(grid):
    return search(grid, False)


def a_star(grid):
    return search(grid, True)


def show(grid, visited, path):
    for row in range(len(grid)):
        line = ""
        for col in range(len(grid[row])):
            mark = grid[row][col]
            if mark == ".":
                if (row, col) in path:
                    mark = "*"
                elif (row, col) in visited:
                    mark = "o"
            line = line + mark
        print(line)


def solve_map(title, grid):
    print("=====", title, "=====")
    show(grid, [], [])
    for name, method in [("Greedy", greedy), ("A*", a_star)]:
        visited, path = method(grid)
        print()
        print(name)
        show(grid, visited, path)
        print("Visited cells :", len(visited))
        if path:
            print("Path length   :", len(path) - 1)
        else:
            print("No path found")
    print()


print("===== Task A =====")
for amount in [68, 41, 99]:
    show_coins([25, 10, 5, 1], amount)

print("===== Task B =====")
show_coins([4, 3, 1], 6)
show_coins([9, 6, 5, 1], 11)

print("===== Task C =====")
activities = [("A", 1, 4), ("B", 3, 5), ("C", 0, 6), ("D", 5, 7), ("E", 3, 9), ("F", 5, 9),
              ("G", 6, 10), ("H", 8, 11), ("I", 8, 12), ("J", 2, 14), ("K", 12, 16)]

for title, rule in [("Earliest end time", end_time),
                    ("Earliest start time", start_time),
                    ("Shortest duration", duration)]:
    chosen = select_activities(activities, rule)
    print(title, ":", chosen, "Count:", len(chosen))
print()

lab_map = [
    "..........",
    "...#......",
    "...#......",
    "...#####..",
    ".S.#...#E.",
    "...#...#..",
    ".......##.",
    "..####.##.",
    ".......##.",
    "..........",
]

open_map = [row.replace("#", ".") for row in lab_map]

my_map = [
    "..........",
    "......#...",
    "......#...",
    "..#...#...",
    "S.#...#..E",
    "..#...#...",
    "..#...#...",
    "..#####...",
    "..........",
    "..........",
]

solve_map("Open map", open_map)
solve_map("Lab map", lab_map)
solve_map("My map", my_map)
