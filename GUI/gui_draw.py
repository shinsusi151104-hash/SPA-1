from routing_algorithms import reconstruct_path


def draw(self):
    # ===== GIỮ LẠI TRỤC =====
    xlim = self.ax.get_xlim()
    ylim = self.ax.get_ylim()

    self.ax.clear()

    # ===== KHÔI PHỤC TRỤC =====
    self.ax.set_xlim(xlim)
    self.ax.set_ylim(ylim)

    # ===== draw edges =====
    is_directed = (self.algo.get() == 'Bellman-Ford')
    seen_edges = set()

    for u, (x1, y1) in self.graph.nodes.items():
        for v, w in self.graph.adj.get(u, []):
            if not is_directed:
                if (v, u) in seen_edges:
                  continue

            x2, y2 = self.graph.nodes[v]

            if is_directed:
                # Vẽ mũi tên cho Bellman-Ford
                self.ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                                 arrowprops=dict(arrowstyle="->", color='#999', lw=1.5, shrinkA=5, shrinkB=5))
            else:
                # Vẽ đường thẳng cho Dijkstra/A*
                self.ax.plot([x1, x2], [y1, y2], color='#999', zorder=1)
            # vẽ trọng số (số nguyên)
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            # vector vuông góc để đẩy text ra khỏi cạnh
            self.ax.text(mx, my + 0.2, f'{int(w)}', fontsize=9, color='black')
            seen_edges.add((u, v))





    # ===== draw nodes =====
    for nid, (x, y) in self.graph.nodes.items():
        color = 'skyblue'
        size = 80
        if nid == self.selected_node:
            color = 'orange'
            size = 160
        self.ax.scatter([x], [y], s=size, zorder=3, edgecolors='k')
        self.ax.text(x + 0.12, y + 0.12, nid, fontsize=9, zorder=4)

    # ===== highlight selected edge =====
    if self.selected_edge:
        u, v = self.selected_edge
        if u in self.graph.nodes and v in self.graph.nodes:
            x1, y1 = self.graph.nodes[u]
            x2, y2 = self.graph.nodes[v]
            self.ax.plot([x1, x2], [y1, y2],
                         color='red', linewidth=3, zorder=5)

    self.ax.set_aspect('equal', adjustable='box')
    self.ax.axis('off')
    self.canvas.draw()


def draw_step(self, step):
    """
    step = ('pop'|'push'|'done', node, closed_set, parent_dict, dist_or_g)
    We'll draw:
     - closed nodes (yellow)
     - frontier nodes (blue outline)
     - for Dijkstra: draw parent->child edges as SSSP tree (blue)
     - for A*: draw path from start->current_goal (red)
     - show g/h texts for A*
    """
    tag, node, closed, parent, dist = step
    # basic base drawing
    self.draw()

    # color closed nodes
    for v in closed:
        if v in self.graph.nodes:
            x, y = self.graph.nodes[v]
            self.ax.scatter([x], [y], s=140, color='yellow', zorder=5)

    # frontier = parent.keys() - closed
    frontier = [n for n in parent.keys() if n not in closed]
    for f in frontier:
        if f in self.graph.nodes:
            x, y = self.graph.nodes[f]
            self.ax.scatter([x], [y], s=100, facecolors='none', edgecolors='blue', linewidths=1.5, zorder=6)

    # show A* annotations (g,h) only when A* selected
    if self.algo.get() == 'A*':
        goal = self.goal_cb.get()
        for nid, (x, y) in self.graph.nodes.items():
            gval = dist.get(nid) if isinstance(dist, dict) else None
            hval = self.graph.euclid(nid, goal) if goal else None
            if gval is not None:
                self.ax.text(x + 0.12, y - 0.35, f'g={gval:.1f}', fontsize=7, zorder=7)
            if hval is not None:
                self.ax.text(x + 0.12, y - 0.6, f'h={hval:.1f}', fontsize=7, zorder=7)

    # ---------- DRAW PATH or TREE ----------
    start = self.start_cb.get()

    if self.algo.get() in ('Dijkstra', 'Bellman-Ford'):
        # draw SSSP tree: for each child->parent draw edge
        for child, par in parent.items():
            if par is None:
                continue
            if par not in self.graph.nodes or child not in self.graph.nodes:
                continue
            x1, y1 = self.graph.nodes[par]
            x2, y2 = self.graph.nodes[child]
            self.ax.plot(
                [x1, x2], [y1, y2],
                color='#1f78b4',
                linewidth=2.2,
                zorder=7,
                alpha=0.95
            )

        # highlight start
        if start in self.graph.nodes:
            xs, ys = self.graph.nodes[start]
            self.ax.scatter(
                [xs], [ys],
                s=180,
                color='#ffcc00',
                zorder=8,
                edgecolors='k'
            )
            self.ax.text(xs + 0.12, ys + 0.12, start, fontsize=9, zorder=9)

    else:
        # A* path drawing (unchanged)
        if tag == 'done' and node:
            cur_goal = node
        else:
            cur_goal = self.goal_cb.get() if self.algo.get() == 'A*' else None

        p = reconstruct_path(parent, start, cur_goal)
        if p:
            xs = [self.graph.nodes[n][0] for n in p]
            ys = [self.graph.nodes[n][1] for n in p]
            self.ax.plot(xs, ys, color='red', linewidth=2.5, zorder=7)

    # redraw
    self.canvas.draw()
