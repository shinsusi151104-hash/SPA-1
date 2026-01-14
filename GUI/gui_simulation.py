import threading, time
from tkinter import messagebox

from routing_algorithms import (
    dijkstra_steps,
    astar_steps,
    bellman_ford_steps
)


def start_sim(self):
    if not self.graph.nodes:
        messagebox.showwarning('No graph', 'Add nodes first')
        return

    s = self.start_cb.get()
    if not s:
        messagebox.showwarning('Select start', 'Choose a start node')
        return

    alg = self.algo.get()

    # ===== SSSP algorithms (no goal needed) =====
    if alg == 'Dijkstra':
        self.gen = dijkstra_steps(self.graph, s, None, stop_at_goal=False)

    elif alg == 'Bellman-Ford':
        self.gen = bellman_ford_steps(self.graph, s, None, stop_at_goal=False)

    # ===== Goal-based algorithms =====
    elif alg == 'A*':
        g = self.goal_cb.get()
        if not g:
            messagebox.showwarning('Select goal', 'A* requires a goal')
            return
        self.gen = astar_steps(self.graph, s, g)

    else:
        messagebox.showerror('Algorithm error', f'Unknown algorithm: {alg}')
        return

    self.running = True
    threading.Thread(target=self._run_loop, daemon=True).start()


def run_loop(self):
    while self.running and self.gen:
        try:
            step = next(self.gen)
        except StopIteration:
            break

        # update GUI in main thread
        self.root.after(0, lambda s=step: self.draw_step(s))
        time.sleep(0.2)

    self.running = False


def stop_sim(self):
    self.running = False


def step_once(self):
    if not self.gen:
        self.start_sim()
        return

    try:
        step = next(self.gen)
    except StopIteration:
        self.gen = None
        return

    self.draw_step(step)


def reset_run(self):
    self.gen = None
    self.running = False
    self.draw()


def on_algo_change(self):
    if not hasattr(self, 'goal_cb'):
        return

    alg = self.algo.get()

    if alg in ('Dijkstra', 'Bellman-Ford'):
        self.goal_cb.set('')
        self.goal_cb.configure(state='disabled')
    else:
        self.goal_cb.configure(state='readonly')


def print_parent_debug(self):
    if not self.gen:
        messagebox.showinfo(
            'Info',
            'No active simulation (parent unknown). Use Step or Start first.'
        )
        return

    messagebox.showinfo(
        'Info',
        'Use Step to progress and check console for debug output.'
    )
