# graph_model.py
"""
graph_model.py

Canonical Graph model for the project.

Internal representation:
 - nodes: dict id -> (x, y)
 - adj: dict id -> list of (neighbor_id, weight)

JSON canonical format (used on save):
{
  "nodes": { "N0": [x, y], "N1": [x, y], ... },
  "edges": [["N0","N1", weight], ...]
}

load_from_file accepts multiple historic formats (list-of-node-objects, dict-of-nodes, etc).
"""
import json
import math
from typing import Dict, Tuple, List, Any


class Graph:
    def __init__(self):
        # nodes: id -> (x,y)
        self.nodes: Dict[str, Tuple[float, float]] = {}
        # adj: id -> list of (neighbor, weight)
        self.adj: Dict[str, List[Tuple[str, float]]] = {}

    def add_node(self, nid: str, x: float = 0.0, y: float = 0.0):
        self.nodes[str(nid)] = (float(x), float(y))
        self.adj.setdefault(str(nid), [])

    def add_edge(self, u: str, v: str, weight: float = 1.0, undirected: bool = True):
        u = str(u); v = str(v)
        if u not in self.nodes:
            self.add_node(u, 0.0, 0.0)
        if v not in self.nodes:
            self.add_node(v, 0.0, 0.0)
        self.adj.setdefault(u, [])
        self.adj.setdefault(v, [])
        self.adj[u].append((v, float(weight)))
        if undirected:
            self.adj[v].append((u, float(weight)))

    def neighbors(self, nid: str):
        return self.adj.get(str(nid), [])

    def euclid(self, a: str, b: str) -> float:
        ax, ay = self.nodes.get(a, (0.0, 0.0))
        bx, by = self.nodes.get(b, (0.0, 0.0))
        return math.hypot(ax - bx, ay - by)

    def save_to_file(self, path: str):
        """
        Save to canonical compact JSON:
          nodes: { id: [x,y], ... }
          edges: [[u,v,w], ...]  (only u<=v entries to avoid duplication)
        """
        nodes_out = {nid: [xy[0], xy[1]] for nid, xy in self.nodes.items()}
        # collect undirected edges once
        seen = set()
        edges_out = []
        for u, nbrs in self.adj.items():
            for v, w in nbrs:
                key = tuple(sorted((u, v)))
                if (key, float(w)) in seen:
                    continue
                # ensure we include only once: decide canonical order
                if u <= v:
                    edges_out.append([u, v, float(w)])
                    seen.add(((u, v), float(w)))
                else:
                    # if reversed order appears but we haven't added canonical, add it
                    if ((v, u), float(w)) not in seen:
                        edges_out.append([v, u, float(w)])
                        seen.add(((v, u), float(w)))
        out = {"nodes": nodes_out, "edges": edges_out}
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(out, fh, indent=2)

    @staticmethod
    def load_from_file(path: str) -> "Graph":
        """
        Load graph from JSON. Accepts several formats:
        - canonical compact:
            {"nodes": {"A":[x,y], ...}, "edges": [["A","B",w], ...]}
        - nodes as list of {"id":..,"x":..,"y":..}, edges as list of {"u":..,"v":..,"weight":..}
        - other small variants
        """
        with open(path, "r", encoding="utf-8") as fh:
            data = json.load(fh)

        g = Graph()

        # --- parse nodes ---
        raw_nodes = data.get("nodes")
        if raw_nodes is None:
            # maybe top-level dict id -> [x,y]
            if isinstance(data, dict):
                # quick heuristic: if all values are lists/tuples of len>=2, treat as nodes
                all_values_pairs = True
                for k, v in data.items():
                    if not (isinstance(v, (list, tuple)) and len(v) >= 2):
                        all_values_pairs = False
                        break
                if all_values_pairs:
                    raw_nodes = data
                else:
                    raise ValueError(f"No 'nodes' key found in {path}")
            else:
                raise ValueError(f"No 'nodes' key found in {path}")

        if isinstance(raw_nodes, dict):
            # id -> [x,y] or id -> {"x":..,"y":..}
            for nid, coords in raw_nodes.items():
                if isinstance(coords, (list, tuple)) and len(coords) >= 2:
                    g.add_node(str(nid), float(coords[0]), float(coords[1]))
                elif isinstance(coords, dict):
                    x = coords.get("x", 0.0)
                    y = coords.get("y", 0.0)
                    g.add_node(str(nid), float(x), float(y))
                else:
                    try:
                        g.add_node(str(nid), float(coords), 0.0)
                    except Exception:
                        g.add_node(str(nid), 0.0, 0.0)
        elif isinstance(raw_nodes, list):
            # list of objects or lists
            for item in raw_nodes:
                if isinstance(item, dict):
                    nid = item.get("id") or item.get("name") or item.get("node")
                    if nid is None:
                        continue
                    x = item.get("x", 0.0)
                    y = item.get("y", 0.0)
                    g.add_node(str(nid), float(x), float(y))
                elif isinstance(item, (list, tuple)) and len(item) >= 3:
                    nid = item[0]
                    x = item[1]
                    y = item[2]
                    g.add_node(str(nid), float(x), float(y))
                else:
                    continue
        else:
            raise ValueError("Unknown nodes format")

        # --- parse edges ---
        raw_edges = data.get("edges", [])
        if isinstance(raw_edges, list):
            for e in raw_edges:
                if isinstance(e, dict):
                    u = e.get("u") or e.get("from") or e.get("src") or e.get("source")
                    v = e.get("v") or e.get("to") or e.get("dst") or e.get("target")
                    w = e.get("weight", e.get("w", 1.0))
                elif isinstance(e, (list, tuple)) and len(e) >= 2:
                    u = e[0]; v = e[1]; w = e[2] if len(e) > 2 else 1.0
                else:
                    continue
                if u is None or v is None:
                    continue
                try:
                    w = float(w)
                except Exception:
                    w = 1.0
                g.add_edge(str(u), str(v), w, undirected=True)
        else:
            raise ValueError("Unknown edges format")

        # ensure isolated nodes have adj entry
        for nid in list(g.nodes.keys()):
            g.adj.setdefault(nid, [])

        return g

    def to_canonical_dict(self) -> Dict[str, Any]:
        """Return the canonical dict without writing to file."""
        nodes_out = {nid: [xy[0], xy[1]] for nid, xy in self.nodes.items()}
        edges_out = []
        seen = set()
        for u, nbrs in self.adj.items():
            for v, w in nbrs:
                key = tuple(sorted((u, v)))
                keyw = (key[0], key[1], float(w))
                if keyw in seen:
                    continue
                if u <= v:
                    edges_out.append([u, v, float(w)])
                    seen.add(keyw)
                else:
                    edges_out.append([v, u, float(w)])
                    seen.add(keyw)
        return {"nodes": nodes_out, "edges": edges_out}
