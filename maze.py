import random


def make_maze(row_col_num = 10, size = 200):
    rows = cols = row_col_num
    cells = [[{"N", "E", "S", "W"} for _ in range(cols)] for _ in range(rows)]
    visited = {(0, 0)}
    stack = [(0, 0)]
    directions = [(-1, 0, "N", "S"), (1, 0, "S", "N"), (0, 1, "E", "W"), (0, -1, "W", "E")]

    while stack:
        r, c = stack[-1]
        neighbors = [
            (r + dr, c + dc, w, opp)
            for dr, dc, w, opp in directions
            if 0 <= r + dr < rows and 0 <= c + dc < cols and (r + dr, c + dc) not in visited
        ]
        if neighbors:
            nr, nc, w, opp = random.choice(neighbors)
            cells[r][c].remove(w)
            cells[nr][nc].remove(opp)
            visited.add((nr, nc))
            stack.append((nr, nc))
        else:
            stack.pop()

    cells[0][0].remove("N")
    cells[rows - 1][cols - 1].remove("S")

    walls = []
    for r in range(rows):
        for c in range(cols):
            x0 = c * size - 50
            x1 = x0 + size
            y0 = -r * size - 50
            y1 = y0 + size

            if "N" in cells[r][c]:
                walls.append([(x0, y1), (x1, y1), (255, 255, 50)])
            if "W" in cells[r][c]:
                walls.append([(x0, y0), (x0, y1), (255, 255, 50)])
            if c == cols - 1 and "E" in cells[r][c]:
                walls.append([(x1, y0), (x1, y1), (255, 255, 50)])
            if r == rows - 1 and "S" in cells[r][c]:
                walls.append([(x0, y0), (x1, y0), (255, 255, 50)])

    return walls
