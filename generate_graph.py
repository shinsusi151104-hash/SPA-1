# generate_graph.py
import random
import argparse
from graph_model import Graph

def generate_random_graph(n=10, k=3, width=100, height=100, seed=None):
    if seed is not None:
        random.seed(seed)
    g = Graph()
    for i in range(n):
        nid = f"N{i}"
        x = random.uniform(5, width-5)
        y = random.uniform(5, height-5)
        g.add_node(nid, x, y)

    ids = list(g.nodes.keys())
    for u in ids:
        dists = []
        for v in ids:
            if u == v: continue
            d = g.euclid(u, v)
            dists.append((d, v))
        dists.sort()
        for _, v in dists[:k]:
            if v not in g.adj[u]:
                g.add_edge(u, v, weight=round(g.euclid(u,v), 3))

    # ensure connected
    if not g.is_connected():
        # connect components
        visited = set()
        comps = []
        for node in g.nodes:
            if node in visited: continue
            stack = [node]; comp = set()
            while stack:
                x = stack.pop()
                if x in comp: continue
                comp.add(x); visited.add(x)
                for nx,_ in g.neighbors(x):
                    if nx not in comp:
                        stack.append(nx)
            comps.append(list(comp))
        for i in range(len(comps)-1):
            u = comps[i][0]
            v = comps[i+1][0]
            g.add_edge(u, v, weight=round(g.euclid(u,v),3))
    return g

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=12)
    parser.add_argument("--k", type=int, default=3)
    parser.add_argument("--out", type=str, default="graph_sample.json")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    g = generate_random_graph(n=args.n, k=args.k, seed=args.seed)
    g.save_to_file(args.out)
    print("Saved", args.out)
