# Movement rules and grid helpers.

GRID_ROWS = 20
GRID_COLS = 20

# Movement order: Up, Right, Bottom, Bottom-Right, Left, Top-Left
MOVES = [
    (-1, 0),    #UP
    (0, 1),     #RIGHT
    (1, 0),     #DOWN
    (1, 1),     #DOWN-RIGHT
    (0, -1),    #LEFT
    (-1, -1),   #UP-LEFT
]

# Diagonal moves such as (-1, 1) and (1, -1) are not allowed as per rules.

def in_bounds(node):
    r, c = node
    return 0 <= r < GRID_ROWS and 0 <= c < GRID_COLS


def neighbors(node, walls):
    for dr, dc in MOVES:
        nr, nc = node[0] + dr, node[1] + dc
        nxt = (nr, nc)
        if in_bounds(nxt) and nxt not in walls:
            yield nxt
