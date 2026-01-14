
from routing_algorithms import Graph
from tkinter import  filedialog, messagebox


def load_json(self):
    p = filedialog.askopenfilename(filetypes=[('JSON', '*.json')])
    if not p:
        return
    try:
        if self.algo.get() == 'Bellman-Ford':
            g = Graph.load(p, directed=True)
        else:
            g = Graph.load(p, directed=False)
    except Exception as exc:
        messagebox.showerror('Error', str(exc))
        return
    self.graph = g
    self.node_counter = len(g.nodes)
    self.update_cbs()
    self.draw()


def save_json(self):
    p = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('JSON', '*.json')])
    if not p:
        return
    data = {'nodes': {k: list(v) for k, v in self.graph.nodes.items()}, 'edges': []}
    seen = set()
    for u, nbrs in self.graph.adj.items():
        for v, w in nbrs:
            if (v, u) in seen:
                continue
            data['edges'].append([u, v, w])
            seen.add((u, v))
    import json
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    messagebox.showinfo('Saved', 'Graph saved')
