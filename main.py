from blessed import Terminal

NUM_ROBOTS = 32
GRID_MIN_X = -4
GRID_MAX_X = 80
GRID_MIN_Y = -4
GRID_MAX_Y = 50

W = "W"
B = "B"
_ = "*"

RULES = [
    (((W, W, W), (W, W, W), (W, W, W)), B, lambda x, y: (2 * x - 1, y + 1)),
    (((W, W, W), (W, W, W), (_, _, B)), B, lambda x, y: (x, y - 1)),
    (((W, B, W), (_, _, B), (W, W, W)), W, lambda x, y: (x, y + 1)),
    (((W, W, W), (W, B, W), (_, W, B)), W, lambda x, y: (x + 1, y)),
    (((W, W, W), (W, W, W), (W, B, W)), B, lambda x, y: (x, y + 1)),
]

RULES_ = [
    (((W, W, W), (W, W, W), (W, W, W)), B, lambda x, y: (x, y)),
    (((W, W, W), (W, B, B), (W, W, W)), B, lambda x, y: (x, y + 1)),
    (((W, W, W), (W, W, W), (W, B, W)), B, lambda x, y: (x, y + 1)),
]

RULES = [
    (((W, W, W), (W, W, W), (W, W, W)), B, lambda x, y: (2 * x, y + 1)),
    (((W, W, W), (W, W, W), (_, B, B)), B, lambda x, y: (x - 1, y - 1)),
    (((_, W, B), (_, _, B), (W, W, W)), W, lambda x, y: (x + 1, y + 2)),
    (((W, W, W), (W, W, W), (W, B, W)), B, lambda x, y: (x, y + 1)),
]

DEFAULT_RULE = (W, lambda x, y: (x, y))


def get_cell(grid, x, y):
    return grid.get((x, y), W)


def match_pattern(grid, pattern, x, y):
    for dy in range(3):
        for dx in range(3):
            expected = pattern[2 - dy][dx]
            if expected == _:
                continue
            actual = get_cell(grid, x + dx - 1, y + dy - 1)
            if expected != actual:
                return False
    return True


def find_rule(grid, x, y):
    for pattern, color, move in RULES:
        if match_pattern(grid, pattern, x, y):
            return color, move
    return DEFAULT_RULE


def simulate_step(grid, robots):
    new_grid = dict(grid)
    actions = []
    for rx, ry in robots:
        color, move_fn = find_rule(grid, rx, ry)
        nx, ny = move_fn(rx, ry)
        actions.append((rx, ry, color, nx, ny))
    for rx, ry, color, _, _ in actions:
        new_grid[rx, ry] = color
    new_robots = [(nx, ny) for _, _, _, nx, ny in actions]
    return new_grid, new_robots


def render(term, grid, robots, iteration):
    robot_set = set(robots)
    lines = []
    lines.append(f"Iteration: {iteration}")
    lines.append("")
    for y in range(GRID_MAX_Y, GRID_MIN_Y - 1, -1):
        row = ""
        for x in range(GRID_MIN_X, GRID_MAX_X + 1):
            cell_color = term.on_blue if get_cell(grid, x, y) == B else term.on_red
            if (x, y) in robot_set:
                row += cell_color(term.white("R"))
            else:
                row += cell_color(" ")
        lines.append(row)
    print(term.home + term.clear)
    for line in lines:
        print(line)


def main():
    term = Terminal()
    robots = [(i, 0) for i in range(NUM_ROBOTS)]
    history = [({}, robots)]
    iteration = 0
    with term.fullscreen(), term.cbreak(), term.hidden_cursor():
        while True:
            grid, robots = history[iteration]
            render(term, grid, robots, iteration)
            key = term.inkey()
            if key.lower() == "q":
                break
            elif key.code == term.KEY_RIGHT:
                if iteration == len(history) - 1:
                    history.append(simulate_step(*history[-1]))
                iteration += 1
            elif key.code == term.KEY_LEFT:
                if iteration > 0:
                    iteration -= 1


if __name__ == "__main__":
    main()
