from math import sqrt
import heapq
import json


class Graph:
    def __init__(self):
        # nodes: id -> (x,y)
        self.nodes = {}
        # adj: id -> list of (neighbor, weight)
        self.adj = {}

    @staticmethod
    def load(path: str, directed: bool = False):  # Them tham so directed
        g = Graph()
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        # expect data['nodes'] as {id: [x,y]} and data['edges'] as [[u,v,w],...]
        g.nodes = {str(k): (float(v[0]), float(v[1])) for k, v in data.get('nodes', {}).items()}
        g.adj = {k: [] for k in g.nodes}

        for e in data.get('edges', []):
            if len(e) < 3: continue
            u, v, w = str(e[0]), str(e[1]), float(e[2])

            if u not in g.adj: g.adj[u] = []
            g.adj[u].append((v, w))

            if not directed:
                if v not in g.adj: g.adj[v] = []
                g.adj[v].append((u, w))
        return g

    def neighbors(self, u):
        return list(self.adj.get(u, []))

    def euclid(self, a, b):
        if a not in self.nodes or b not in self.nodes: return 0.0
        x1, y1 = self.nodes[a];
        x2, y2 = self.nodes[b]
        return sqrt((x1 - x2) ** 2 + (y1 - y2) ** 2)

    # helper to add/remove nodes/edges
    def add_node(self, nid, x, y):
        self.nodes[nid] = (x, y)
        if nid not in self.adj: self.adj[nid] = []

    def remove_node(self, nid):
        if nid in self.nodes: del self.nodes[nid]
        if nid in self.adj: del self.adj[nid]
        for u in list(self.adj.keys()):
            self.adj[u] = [(v, w) for (v, w) in self.adj[u] if v != nid]

    def add_edge(self, u, v, w):
        if u not in self.adj: self.adj[u] = []
        if v not in self.adj: self.adj[v] = []
        # avoid duplicates
        if not any(x == v for x, _ in self.adj[u]):
            self.adj[u].append((v, w))
        if not any(x == u for x, _ in self.adj[v]):
            self.adj[v].append((u, w))

    def set_edge_weight(self, u, v, w):
        if u in self.adj:
            self.adj[u] = [(x, w if x == v else ww) for x, ww in self.adj[u]]
        if v in self.adj:
            self.adj[v] = [(x, w if x == u else ww) for x, ww in self.adj[v]]

    def remove_edge(self, u, v):
        if u in self.adj:
            self.adj[u] = [(x, ww) for x, ww in self.adj[u] if x != v]
        if v in self.adj:
            self.adj[v] = [(x, ww) for x, ww in self.adj[v] if x != u]


# ------------------ Algorithms (generators) ------------------

def dijkstra_steps(graph: Graph, start: str, goal: str, stop_at_goal: bool = True):
    """Yields ('pop'/'push'/'done', node, closed_set, parent_dict, dist_dict)"""
    pq = [(0.0, start)]
    dist = {start: 0.0}
    parent = {}
    closed = set()

    seen = set()
    while pq:
        d, u = heapq.heappop(pq)
        if u in seen: continue
        seen.add(u)
        closed.add(u)
        yield 'pop', u, set(closed), dict(parent), dict(dist)
        if stop_at_goal and u == goal:
            yield 'done', u, set(closed), dict(parent), dict(dist)
            return
        for v, w in graph.neighbors(u):
            nd = d + w
            if nd < dist.get(v, float('inf')):
                dist[v] = nd
                parent[v] = u
                heapq.heappush(pq, (nd, v))
                yield 'push', v, set(closed), dict(parent), dict(dist)
    yield 'done', None, set(closed), dict(parent), dict(dist)


def astar_steps(graph: Graph, start: str, goal: str, heuristic=None):
    """Yields ('pop'/'push'/'done', node, closed_set, parent_dict, gscore_dict)"""
    if heuristic is None:
        heuristic = lambda g, a, b: g.euclid(a, b)

    open_heap = [(heuristic(graph, start, goal), 0.0, start)]
    gscore = {start: 0.0}
    parent = {}
    closed = set()
    seen = set()

    while open_heap:
        f, g_cost, u = heapq.heappop(open_heap)
        if u in closed: continue
        closed.add(u)
        yield 'pop', u, set(closed), dict(parent), dict(gscore)
        if u == goal:
            yield 'done', u, set(closed), dict(parent), dict(gscore)
            return
        for v, w in graph.neighbors(u):
            tentative = g_cost + w
            if tentative < gscore.get(v, float('inf')):
                gscore[v] = tentative
                parent[v] = u
                heapq.heappush(open_heap, (tentative + heuristic(graph, v, goal), tentative, v))
                yield 'push', v, set(closed), dict(parent), dict(gscore)
    yield 'done', None, set(closed), dict(parent), dict(gscore)


def bellman_ford_steps(graph: Graph, start: str, goal: str, stop_at_goal: bool = True):
    """
    Yields ('relax'/'done', node, closed_set, parent_dict, dist_dict)
    Style compatible with other *_steps algorithms
    """
    # Khởi tạo
    dist = {u: float('inf') for u in graph.nodes}
    parent = {}
    dist[start] = 0.0

    closed = set()
    nodes = list(graph.nodes.keys())

    # Bellman–Ford relaxation |V|-1 lần
    for _ in range(len(nodes) - 1):
        updated = False
        for u in nodes:
            if dist[u] == float('inf'):
                continue
            for v, w in graph.neighbors(u):
                if dist[u] + w < dist.get(v, float('inf')):
                    dist[v] = dist[u] + w
                    parent[v] = u
                    updated = True
                    closed.add(u)

                    yield 'relax', v, set(closed), dict(parent), dict(dist)

        if not updated:
            break

    # Kiểm tra chu trình âm
    for u in nodes:
        if dist[u] == float('inf'):
            continue
        for v, w in graph.neighbors(u):
            if dist[u] + w < dist.get(v, float('inf')):
                print("Negative cycle detected")
                break

    yield 'done', None, set(closed), dict(parent), dict(dist)


def reconstruct_path(parent: dict, start: str, goal: str):
    if goal is None: return []
    if goal == start: return [start]
    cur = goal
    path = []
    while cur in parent:
        path.append(cur)
        cur = parent[cur]
    if cur == start:
        path.append(start)
        path.reverse()
        return path
    return []
