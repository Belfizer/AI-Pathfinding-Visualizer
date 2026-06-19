import heapq
from collections import deque
from itertools import count

from movement import neighbors


def reconstruct_path(parents, start, target):
    if target not in parents and target != start:
        return []
    path = [target]
    cur = target
    while cur != start:
        cur = parents[cur]
        path.append(cur)
    path.reverse()
    return path


def bfs(start, target, walls):
    queue = deque([start])
    frontier = {start}
    explored = set()
    parents = {}

    while queue:
        current = queue.popleft()
        frontier.discard(current)
        explored.add(current)
        yield current, frontier.copy(), explored.copy(), None

        if current == target:
            path = reconstruct_path(parents, start, target)
            yield current, frontier.copy(), explored.copy(), path
            return

        for nxt in neighbors(current, walls):
            if nxt not in explored and nxt not in frontier:
                parents[nxt] = current
                queue.append(nxt)
                frontier.add(nxt)
        yield current, frontier.copy(), explored.copy(), None


def dfs(start, target, walls):
    stack = [start]
    frontier = {start}
    explored = set()
    parents = {}

    while stack:
        current = stack.pop()
        frontier.discard(current)
        if current in explored:
            continue
        explored.add(current)
        yield current, frontier.copy(), explored.copy(), None

        if current == target:
            path = reconstruct_path(parents, start, target)
            yield current, frontier.copy(), explored.copy(), path
            return

        ordered_neighbors = list(neighbors(current, walls))
        for nxt in reversed(ordered_neighbors):
            if nxt not in explored and nxt not in frontier:
                parents[nxt] = current
                stack.append(nxt)
                frontier.add(nxt)
        yield current, frontier.copy(), explored.copy(), None


def ucs(start, target, walls):
    order = count()
    heap = [(0, next(order), start)]
    frontier = {start}
    explored = set()
    parents = {}
    costs = {start: 0}

    while heap:
        cost, _, current = heapq.heappop(heap)
        if current in explored:
            continue
        frontier.discard(current)
        explored.add(current)
        yield current, frontier.copy(), explored.copy(), None

        if current == target:
            path = reconstruct_path(parents, start, target)
            yield current, frontier.copy(), explored.copy(), path
            return

        for nxt in neighbors(current, walls):
            new_cost = cost + 1
            if nxt not in costs or new_cost < costs[nxt]:
                costs[nxt] = new_cost
                parents[nxt] = current
                heapq.heappush(heap, (new_cost, next(order), nxt))
                if nxt not in frontier:
                    frontier.add(nxt)
        yield current, frontier.copy(), explored.copy(), None


def dls(start, target, walls, depth_limit):
    stack = [(start, 0, [start], {start})]
    explored = set()

    while stack:
        current, depth, path, path_set = stack.pop()
        if current in explored:
            continue
        explored.add(current)
        frontier = {node for node, _, _, _ in stack}
        yield current, frontier.copy(), explored.copy(), None

        if current == target:
            yield current, frontier.copy(), explored.copy(), path
            return

        if depth < depth_limit:
            ordered_neighbors = list(neighbors(current, walls))
            for nxt in reversed(ordered_neighbors):
                if nxt in path_set:
                    continue
                next_depth = depth + 1
                stack.append((nxt, next_depth, path + [nxt], path_set | {nxt}))
        frontier = {node for node, _, _, _ in stack}
        yield current, frontier.copy(), explored.copy(), None


def iddfs(start, target, walls, max_depth):
    for limit in range(max_depth + 1):
        for step in dls(start, target, walls, limit):
            yield step


def bidirectional(start, target, walls):
    if start == target:
        yield start, {start}, set(), [start], set()
        return

    q_start = deque([start])
    q_target = deque([target])
    parents_start = {start: None}
    parents_target = {target: None}
    frontier_start = {start}
    frontier_target = {target}
    explored_start = set()
    explored_target = set()

    meeting = None

    while q_start and q_target:
        # Process one step from start side
        if q_start:
            current = q_start.popleft()
            frontier_start.discard(current)
            explored_start.add(current)
            yield current, frontier_start.copy(), explored_start | explored_target, None, frontier_target.copy()

            if current in explored_target:
                meeting = current
                break

            for nxt in neighbors(current, walls):
                if nxt not in parents_start:
                    parents_start[nxt] = current
                    q_start.append(nxt)
                    frontier_start.add(nxt)

        # Process one step from target side
        if q_target:
            current = q_target.popleft()
            frontier_target.discard(current)
            explored_target.add(current)
            yield current, frontier_start.copy(), explored_start | explored_target, None, frontier_target.copy()

            if current in explored_start:
                meeting = current
                break

            for nxt in neighbors(current, walls):
                if nxt not in parents_target:
                    parents_target[nxt] = current
                    q_target.append(nxt)
                    frontier_target.add(nxt)

    if meeting is None:
        yield start, frontier_start.copy(), explored_start | explored_target, [], frontier_target.copy()
        return

    path_start = []
    cur = meeting
    while cur is not None:
        path_start.append(cur)
        cur = parents_start[cur]
    path_start.reverse()

    path_target = []
    cur = parents_target[meeting]
    while cur is not None:
        path_target.append(cur)
        cur = parents_target[cur]

    full_path = path_start + path_target
    yield meeting, frontier_start.copy(), explored_start | explored_target, full_path, frontier_target.copy()
