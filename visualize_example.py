# visualize_example.py
import matplotlib.pyplot as plt
import networkx as nx
from graph_model import Graph

def draw_graph(g: Graph, title="Graph", show_weights=True, save_path=None):
    G = nx.Graph()
    for nid, (x,y) in g.nodes.items():
        G.add_node(nid, pos=(x,y))
    for u, nbrs in g.adj.items():
        for v, w in nbrs.items():
            if u < v:
                G.add_edge(u, v, weight=round(w,3))

    pos = {n: g.nodes[n] for n in g.nodes}
    plt.figure(figsize=(8,6))
    nx.draw(G, pos=pos, with_labels=True, node_size=300)

    if show_weights:
        labels = nx.get_edge_attributes(G, 'weight')
        nx.draw_networkx_edge_labels(G, pos=pos, edge_labels=labels, font_size=8)

    plt.title(title)
    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print("Saved visualization to", save_path)
    else:
        plt.show()

if __name__ == "__main__":
    g = Graph.load_from_file("graph_small.json")
    draw_graph(g, title="Graph Small", save_path="graph_small.png")
