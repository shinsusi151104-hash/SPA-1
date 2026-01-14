import math
from tkinter import simpledialog, messagebox
from constants import NODE_PICK_R


def add_node_at_center(self):
    name = self._new_name()
    xlim = self.ax.get_xlim()
    ylim = self.ax.get_ylim()
    cx, cy = (xlim[0] + xlim[1]) / 2, (ylim[0] + ylim[1]) / 2
    self.graph.add_node(name, cx, cy)
    self.update_cbs()
    self.draw()


def new_name(self):
    while True:
        name = f'N{self.node_counter}'
        self.node_counter += 1
        if name not in self.graph.nodes:
            return name


def pick_node(self, x, y):
    if x is None or y is None:
        return None
    for nid, (nx, ny) in self.graph.nodes.items():
        if (x - nx) ** 2 + (y - ny) ** 2 <= NODE_PICK_R ** 2:
            return nid
    return None


def pick_edge(self, x, y):
    if x is None or y is None:
        return None

    def dist_to_seg(px, py, x1, y1, x2, y2):
        dx, dy = x2 - x1, y2 - y1
        if dx == 0 and dy == 0:
            return math.hypot(px - x1, py - y1)
        t = ((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy)
        t = max(0, min(1, t))
        projx, projy = x1 + t * dx, y1 + t * dy
        return math.hypot(px - projx, py - projy)

    # tránh trùng cạnh
    seen = set()

    BEST = None
    BEST_DIST = 999

    for u, nbrs in self.graph.adj.items():
        for v, w in nbrs:
            if (u, v) in seen or (v, u) in seen:
                continue
            seen.add((u, v))

            x1, y1 = self.graph.nodes[u]
            x2, y2 = self.graph.nodes[v]

            d = dist_to_seg(x, y, x1, y1, x2, y2)

            # chọn edge gần nhất, nhưng phải nhỏ hơn ngưỡng
            if d < 0.15 and d < BEST_DIST:  # ngưỡng nhỏ = chính xác
                BEST = (u, v)
                BEST_DIST = d

    return BEST


def update_cbs(self):
    vals = sorted(self.graph.nodes.keys())
    self.start_cb['values'] = vals
    self.goal_cb['values'] = vals
    if vals:
        if not self.start_cb.get():
            self.start_cb.set(vals[0])
        if not self.goal_cb.get():
            self.goal_cb.set(vals[-1])


# ---------- selection actions ----------
def rename_selected(self):
    if self.selected_node:
        new = simpledialog.askstring('Rename node', 'New name:', initialvalue=self.selected_node)
        if new:
            self.graph.nodes[new] = self.graph.nodes.pop(self.selected_node)
            self.graph.adj[new] = self.graph.adj.pop(self.selected_node, [])
            for u in list(self.graph.adj.keys()):
                self.graph.adj[u] = [(new if v == self.selected_node else v, w) for v, w in self.graph.adj[u]]
            self.selected_node = new
            self.update_cbs()
            self.draw()
    elif self.selected_edge:
        u, v = self.selected_edge
        w = simpledialog.askfloat('Edit weight', f'Edge {u}-{v} weight:', initialvalue=self._edge_weight(u, v))
        if w is not None:
            self.graph.set_edge_weight(u, v, w)
            self.draw()


def delete_selected(self):
    if self.selected_node:
        nid = self.selected_node
        self.graph.remove_node(nid)
        self.selected_node = None
        self.update_cbs()
        self.draw()
    elif self.selected_edge:
        u, v = self.selected_edge
        self.graph.remove_edge(u, v)
        self.selected_edge = None
        self.draw()


def edge_weight(self, u, v):
    for x, w in self.graph.adj.get(u, []):
        if x == v:
            return w
    for x, w in self.graph.adj.get(v, []):
        if x == u:
            return w
    return 1.0


def edit_edge_weight_prompt(self):
    if self.selected_edge:
        u, v = self.selected_edge
        w = simpledialog.askfloat('Edit weight', f'Edge {u}-{v} weight:', initialvalue=self._edge_weight(u, v))
        if w is not None:
            self.graph.set_edge_weight(u, v, w)
            self.draw()
    else:
        messagebox.showinfo('Info', 'Select an edge (Mode: Edge or Run) first')
