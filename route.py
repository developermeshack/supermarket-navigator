"""Find a short walking route through a supermarket laid out as a grid."""
from collections import deque


def distances(grid, start):
    """Breadth-first search. Returns {cell: (steps, previous cell)} for every reachable cell."""
    found = {start: (0, None)}
    queue = deque([start])
    while queue:
        row, col = queue.popleft()
        for cell in ((row + 1, col), (row - 1, col), (row, col + 1), (row, col - 1)):
            r, c = cell
            inside = 0 <= r < len(grid) and 0 <= c < len(grid[r])
            if inside and grid[r][c] != "#" and cell not in found:
                found[cell] = (found[(row, col)][0] + 1, (row, col))
                queue.append(cell)
    return found


def path_to(found, end):
    """Walk back from the end cell to the start cell."""
    path = []
    while end is not None:
        path.append(end)
        end = found[end][1]
    return path[::-1]


def plan(grid, start, end, stops):
    """Visit every stop, always going to the nearest one next, then walk to the end.

    `stops` is a list of (name, cell). Returns (order of names, list of cells walked).
    Going to the nearest stop is quick and usually good, but not always the shortest route.
    """
    remaining = list(stops)
    order, walked, here = [], [start], start
    while remaining:
        found = distances(grid, here)
        reachable = [stop for stop in remaining if stop[1] in found]
        if not reachable:
            names = ", ".join(name for name, _ in remaining)
            raise ValueError(f"No way to reach: {names}")
        nearest = min(reachable, key=lambda stop: found[stop[1]][0])
        walked += path_to(found, nearest[1])[1:]
        order.append(nearest[0])
        remaining.remove(nearest)
        here = nearest[1]
    found = distances(grid, here)
    if end not in found:
        raise ValueError("No way to reach the checkout")
    walked += path_to(found, end)[1:]
    return order, walked
