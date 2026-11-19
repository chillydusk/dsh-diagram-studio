"""Orthogonal routing for block diagrams.

Direct side-to-side candidates are tried first.  If they are blocked, a
deterministic A* on a coarse grid routes around inflated node rectangles.
The result is always axis-aligned; crossings with other edges are counted and
reported, never silently ignored.
"""

from __future__ import annotations

import heapq
import math
from dataclasses import dataclass

from .errors import RoutingError


@dataclass
class Route:
    points: list[tuple[float, float]]
    method: str
    length: float
    bends: int
    warning: str = ""

    @property
    def orientation(self) -> str:
        if len(self.points) < 2:
            return "horizontal"
        (x1, y1), (x2, y2) = self.points[0], self.points[-1]
        if abs(y1 - y2) < 0.01:
            return "horizontal"
        if abs(x1 - x2) < 0.01:
            return "vertical"
        return "mixed"


def _inflate(rect: tuple[float, float, float, float], margin: float) -> tuple[float, float, float, float]:
    x, y, w, h = rect
    return (x - margin, y - margin, w + margin * 2, h + margin * 2)


def _inside(point: tuple[float, float], rect: tuple[float, float, float, float], margin: float = 0.0) -> bool:
    x, y, w, h = rect
    return x + margin < point[0] < x + w - margin and y + margin < point[1] < y + h - margin


def _segment_clear(a: tuple[float, float], b: tuple[float, float], obstacles: list[tuple[float, float, float, float]], margin: float = 4.0) -> bool:
    x1, y1 = a
    x2, y2 = b
    for rect in obstacles:
        x, y, w, h = _inflate(rect, margin)
        if abs(y1 - y2) < 0.01:
            if y <= y1 <= y + h and max(min(x1, x2), x) < min(max(x1, x2), x + w) - 0.01:
                return False
        elif abs(x1 - x2) < 0.01:
            if x <= x1 <= x + w and max(min(y1, y2), y) < min(max(y1, y2), y + h) - 0.01:
                return False
        else:
            return False
    return True


def _simplify(points: list[tuple[float, float]]) -> list[tuple[float, float]]:
    if len(points) <= 2:
        return points
    out = [points[0]]
    for point in points[1:]:
        if abs(point[0] - out[-1][0]) < 0.01 and abs(point[1] - out[-1][1]) < 0.01:
            continue
        if len(out) >= 2:
            ax, ay = out[-2]
            bx, by = out[-1]
            cx, cy = point
            if (abs(ax - bx) < 0.01 and abs(bx - cx) < 0.01) or (abs(ay - by) < 0.01 and abs(by - cy) < 0.01):
                out[-1] = point
                continue
        out.append(point)
    return out


def _length(points: list[tuple[float, float]]) -> float:
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(points, points[1:]))


def _bends(points: list[tuple[float, float]]) -> int:
    return max(0, len(points) - 2)


def _side_point(box: tuple[float, float, float, float], side: str, coord: float) -> tuple[float, float]:
    x, y, w, h = box
    if side == "left":
        return (x, min(max(coord, y + 8), y + h - 8))
    if side == "right":
        return (x + w, min(max(coord, y + 8), y + h - 8))
    if side == "top":
        return (min(max(coord, x + 8), x + w - 8), y)
    return (min(max(coord, x + 8), x + w - 8), y + h)


def _candidate_paths(src: tuple[float, float, float, float], dst: tuple[float, float, float, float]) -> list[list[tuple[float, float]]]:
    sx, sy, sw, sh = src
    dx, dy, dw, dh = dst
    scx, scy = sx + sw / 2, sy + sh / 2
    dcx, dcy = dx + dw / 2, dy + dh / 2
    out: list[list[tuple[float, float]]] = []

    overlap_y0, overlap_y1 = max(sy, dy), min(sy + sh, dy + dh)
    overlap_x0, overlap_x1 = max(sx, dx), min(sx + sw, dx + dw)

    if overlap_y1 - overlap_y0 > 1:
        y = (overlap_y0 + overlap_y1) / 2
        if dcx >= scx:
            out.append([_side_point(src, "right", y), _side_point(dst, "left", y)])
        else:
            out.append([_side_point(src, "left", y), _side_point(dst, "right", y)])
    if overlap_x1 - overlap_x0 > 1:
        x = (overlap_x0 + overlap_x1) / 2
        if dcy >= scy:
            out.append([_side_point(src, "bottom", x), _side_point(dst, "top", x)])
        else:
            out.append([_side_point(src, "top", x), _side_point(dst, "bottom", x)])

    # L-shapes through a mid channel.
    if dcx >= scx:
        s_side, d_side = "right", "left"
    else:
        s_side, d_side = "left", "right"
    start = _side_point(src, s_side, scy)
    end = _side_point(dst, d_side, dcy)
    mid_x = (start[0] + end[0]) / 2
    out.append([start, (mid_x, start[1]), (mid_x, end[1]), end])

    if dcy >= scy:
        s_side_v, d_side_v = "bottom", "top"
    else:
        s_side_v, d_side_v = "top", "bottom"
    start_v = _side_point(src, s_side_v, scx)
    end_v = _side_point(dst, d_side_v, dcx)
    mid_y = (start_v[1] + end_v[1]) / 2
    out.append([start_v, (start_v[0], mid_y), (end_v[0], mid_y), end_v])

    return out


def _astar(
    start: tuple[float, float],
    end: tuple[float, float],
    obstacles: list[tuple[float, float, float, float]],
    width: float,
    height: float,
    step: float = 12.0,
) -> list[tuple[float, float]] | None:
    cols = max(2, int(width // step) + 1)
    rows = max(2, int(height // step) + 1)

    def to_cell(point: tuple[float, float]) -> tuple[int, int]:
        return (int(round(point[0] / step)), int(round(point[1] / step)))

    def to_point(cell: tuple[int, int]) -> tuple[float, float]:
        return (cell[0] * step, cell[1] * step)

    blocked = [[False] * cols for _ in range(rows)]
    for rect in obstacles:
        x, y, w, h = _inflate(rect, 8)
        c0 = max(0, int(math.floor(x / step)))
        c1 = min(cols - 1, int(math.ceil((x + w) / step)))
        r0 = max(0, int(math.floor(y / step)))
        r1 = min(rows - 1, int(math.ceil((y + h) / step)))
        for r in range(r0, r1 + 1):
            for c in range(c0, c1 + 1):
                px, py = c * step, r * step
                if x <= px <= x + w and y <= py <= y + h:
                    blocked[r][c] = True

    start_cell = to_cell(start)
    end_cell = to_cell(end)

    def nearest_free(cell: tuple[int, int]) -> tuple[int, int] | None:
        if 0 <= cell[0] < cols and 0 <= cell[1] < rows and not blocked[cell[1]][cell[0]]:
            return cell
        best = None
        best_d = 1e9
        for radius in range(1, 12):
            for dc in range(-radius, radius + 1):
                for dr in range(-radius, radius + 1):
                    c, r = cell[0] + dc, cell[1] + dr
                    if 0 <= c < cols and 0 <= r < rows and not blocked[r][c]:
                        d = dc * dc + dr * dr
                        if d < best_d:
                            best_d, best = d, (c, r)
            if best:
                return best
        return None

    start_cell = nearest_free(start_cell)
    end_cell = nearest_free(end_cell)
    if not start_cell or not end_cell:
        return None

    def h(cell: tuple[int, int]) -> int:
        return abs(cell[0] - end_cell[0]) + abs(cell[1] - end_cell[1])

    neighbors = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    heap: list[tuple[int, int, int, int, int, int]] = []
    seq = 0
    heapq.heappush(heap, (h(start_cell), 0, seq, start_cell[0], start_cell[1], -1))
    best: dict[tuple[int, int, int], int] = {}
    parent: dict[tuple[int, int, int], tuple[int, int, int] | None] = {}
    goal_state = None
    expanded = 0
    while heap:
        f, g, _, c, r, direction = heapq.heappop(heap)
        state = (c, r, direction)
        if state in best and best[state] < g:
            continue
        best[state] = g
        expanded += 1
        if expanded > 250000:
            break
        if (c, r) == end_cell:
            goal_state = state
            break
        for nd, (dc, dr) in enumerate(neighbors):
            nc, nr = c + dc, r + dr
            if not (0 <= nc < cols and 0 <= nr < rows) or blocked[nr][nc]:
                continue
            turn = 0 if direction in (-1, nd) else 1
            ng = g + 1 + turn * 5
            ns = (nc, nr, nd)
            if ng < best.get(ns, 10**9):
                best[ns] = ng
                parent[ns] = state
                seq += 1
                heapq.heappush(heap, (ng + h((nc, nr)), ng, seq, nc, nr, nd))
    if goal_state is None:
        return None

    cells: list[tuple[int, int]] = []
    state: tuple[int, int, int] | None = goal_state
    while state is not None:
        cells.append((state[0], state[1]))
        state = parent.get(state)
    cells.reverse()
    points = [to_point(cell) for cell in cells]
    if points:
        points[0] = start
        points[-1] = end
    return _simplify(points)


def route_edge(
    src: tuple[float, float, float, float],
    dst: tuple[float, float, float, float],
    obstacles: list[tuple[float, float, float, float]],
    canvas: tuple[float, float],
    *,
    force_side: str | None = None,
) -> Route:
    other = [r for r in obstacles if r != src and r != dst]
    candidates = _candidate_paths(src, dst)
    best: list[tuple[float, float]] | None = None
    best_score = 1e18
    for points in candidates:
        points = _simplify(points)
        if len(points) < 2:
            continue
        if not all(_segment_clear(a, b, other) for a, b in zip(points, points[1:])):
            continue
        score = _length(points) + _bends(points) * 18
        if score < best_score:
            best_score, best = score, points
    if best is not None:
        return Route(best, "direct", _length(best), _bends(best))

    start_candidates = _candidate_paths(src, dst)
    starts = [p[0] for p in start_candidates]
    ends = [p[-1] for p in start_candidates]
    for start in starts:
        for end in ends:
            path = _astar(start, end, other, canvas[0], canvas[1])
            if path:
                path = _simplify(path)
                return Route(path, "astar", _length(path), _bends(path))
    # Last resort: a dogleg that may cross something; report it instead of hiding it.
    fallback = _candidate_paths(src, dst)[0]
    return Route(
        _simplify(fallback),
        "fallback",
        _length(fallback),
        _bends(fallback),
        warning="正交避障未找到路径，已退回直连 L 形；请调整层/列或增加通道",
    )


def count_crossings(routes: dict[str, Route]) -> tuple[int, list[tuple[str, str]]]:
    segments: list[tuple[str, tuple[float, float], tuple[float, float]]] = []
    for edge_id, route in routes.items():
        for a, b in zip(route.points, route.points[1:]):
            segments.append((edge_id, a, b))
    count = 0
    pairs: list[tuple[str, str]] = []
    for i, (id1, a1, b1) in enumerate(segments):
        for id2, a2, b2 in segments[i + 1 :]:
            if id1 == id2:
                continue
            if _intersects(a1, b1, a2, b2):
                count += 1
                pairs.append((id1, id2))
    return count, pairs


def _intersects(a1: tuple[float, float], b1: tuple[float, float], a2: tuple[float, float], b2: tuple[float, float]) -> bool:
    h1, h2 = abs(a1[1] - b1[1]) < 0.01, abs(a2[1] - b2[1]) < 0.01
    v1, v2 = abs(a1[0] - b1[0]) < 0.01, abs(a2[0] - b2[0]) < 0.01
    if h1 and h2:
        return False
    if v1 and v2:
        return False
    if h1 and v2:
        y, x = a1[1], a2[0]
        xmin, xmax = sorted((a1[0], b1[0]))
        ymin, ymax = sorted((a2[1], b2[1]))
        if not (xmin + 0.01 < x < xmax - 0.01 and ymin + 0.01 < y < ymax - 0.01):
            return False
        return True
    if v1 and h2:
        x, y = a1[0], a2[1]
        ymin, ymax = sorted((a1[1], b1[1]))
        xmin, xmax = sorted((a2[0], b2[0]))
        if not (ymin + 0.01 < y < ymax - 0.01 and xmin + 0.01 < x < xmax - 0.01):
            return False
        return True
    return False


def crossing_advice(crossings: int, node_count: int) -> list[str]:
    if crossings <= 0:
        return []
    advice = [f"检测到 {crossings} 处连线交叉；交叉无圆点=不连接"]
    if node_count > 8:
        advice.append("可尝试换层/换列、把相关节点靠近，或在中间增加一条空白通道")
    if node_count >= 12:
        advice.append("节点较多；若仍拥挤，建议拆成两张图")
    return advice
