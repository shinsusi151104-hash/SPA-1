from tkinter import simpledialog
import math
NODE_PICK_R = 0.4


def on_click(self, event):
    mode = self.mode.get()
    if event.inaxes != self.ax:
        return
    x, y = event.xdata, event.ydata
    if mode == 'edit':
        nid = self.pick_node(x, y)
        if nid:
            self.selected_node = nid
            self.dragging_node = (nid, x, y)
        else:
            name = self._new_name()
            self.graph.add_node(name, x, y)


            self.selected_node = name
            self.dragging_node = (name, x, y)

            self.update_cbs()
            self.draw()

    elif mode == 'edge':
        nid = self.pick_node(x, y)
        if nid:
            self.edge_drag_start = nid
            self.selected_edge = None
        else:
            e = self.pick_edge(x, y)
            if e:
                self.selected_edge = e
                self.selected_node = None
                self.draw()
    elif mode == 'run':
        nid = self.pick_node(x, y)
        if nid:
            self.selected_node = nid
            self.selected_edge = None
            self.draw()
            return
        e = self.pick_edge(x, y)
        if e:
            self.selected_edge = e
            self.selected_node = None
            self.draw()
            return


def on_motion(self, event):
    if self.dragging_node and event.inaxes == self.ax:
        nid, ox, oy = self.dragging_node
        # guard in case user moved outside axes
        if event.xdata is None or event.ydata is None:
            return
        self.graph.nodes[nid] = (event.xdata, event.ydata)
        self.draw()

def on_release(self, event):
    mode = self.mode.get()
    if mode == 'edit' and self.dragging_node:
        self.dragging_node = None
        self.draw()
        return
    if mode == 'edge' and self.edge_drag_start:
        # guard if released outside axes
        if event.xdata is None or event.ydata is None:
            self.edge_drag_start = None
            return
        nid2 = self.pick_node(event.xdata, event.ydata)
        if nid2 and nid2 != self.edge_drag_start:
            x1, y1 = self.graph.nodes[self.edge_drag_start]
            x2, y2 = self.graph.nodes[nid2]
            w = math.hypot(x1 - x2, y1 - y2)
            self.graph.add_edge(self.edge_drag_start, nid2, round(w, 3))
            self.update_cbs()
        self.edge_drag_start = None
        self.draw()
        return


def on_double_click(self, event):
    if event.inaxes != self.ax:
        return
    x, y = event.xdata, event.ydata
    nid = self.pick_node(x, y)
    if nid:
        new = simpledialog.askstring('Rename node', 'New name:', initialvalue=nid)
        if new and new != nid:
            new = str(new)
            self.graph.nodes[new] = self.graph.nodes.pop(nid)
            self.graph.adj[new] = self.graph.adj.pop(nid, [])
            for u, nbrs in list(self.graph.adj.items()):
                self.graph.adj[u] = [(new if v == nid else v, w) for v, w in nbrs]
            if self.start_cb.get() == nid:
                self.start_cb.set(new)
            if self.goal_cb.get() == nid:
                self.goal_cb.set(new)
            self.update_cbs()
            self.draw()
