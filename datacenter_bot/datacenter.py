GRID = [
    "##########",
    "#R   G   #",
    "#  ##    #",
    "#   G    #",
    "#      G #",
    "##########",
]

def grid_size():
    h = len(GRID)
    w = len(GRID[0])
    return w, h


def is_free(x, y):
    w, h = grid_size()
    if not (0 <= x < w and 0 <= y < h):
        return False
    return GRID[y][x] != '#'


def find_robot_start():
    for y, row in enumerate(GRID):
        for x, c in enumerate(row):
            if c == 'R':
                return x, y

def get_gpu_positions():
    positions = []
    for y, row in enumerate(GRID):
        for x, c in enumerate(row):
            if c == 'G':
                positions.append((x, y))
    return positions
