
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from routing_algorithms import Graph


def build_layout(self, root):
    self.root = root
    root.title('Routing Simulator — Editor Mode')

    # ===== Window size / zoom =====
    # Thử phóng to toàn màn hình (Windows). Nếu không được thì dùng size mặc định.
    try:
        root.state('zoomed')
    except Exception:
        root.geometry("1400x800")

    # ===== Styles (fonts, big buttons, etc.) =====
    style = ttk.Style(root)
    # style cho nút to
    style.configure(
        'Big.TButton',
        padding=(10, 6),
        font=('Segoe UI', 11)
    )
    # Label to hơn
    style.configure(
        'Big.TLabel',
        font=('Segoe UI', 11)
    )
    # Radio button / combobox to hơn (nếu hệ điều hành hỗ trợ)
    style.configure(
        'Big.TRadiobutton',
        font=('Segoe UI', 10)
    )
    style.configure(
        'Big.TCombobox',
        font=('Segoe UI', 10)
    )

    # graph + state
    self.graph = Graph()
    self.node_counter = 0

    self.selected_node = None
    self.selected_edge = None
    self.dragging_node = None
    self.edge_drag_start = None

    self.gen = None
    self.running = False

    # =================== LEFT PANEL ===================
    left = ttk.Frame(root)
    left.pack(side='left', fill='y', padx=10, pady=10)
    # Panel rộng hơn (từ 320 -> 420)
    left.configure(width=420)
    left.pack_propagate(False)
    self.left_panel = left

    ttk.Button(
        left, text='New node', style='Big.TButton',
        command=self.add_node_at_center
    ).pack(fill='x', pady=4)

    ttk.Button(
        left, text='Load JSON', style='Big.TButton',
        command=self.load_json
    ).pack(fill='x', pady=4)

    ttk.Button(
        left, text='Save JSON', style='Big.TButton',
        command=self.save_json
    ).pack(fill='x', pady=4)

    ttk.Separator(left, orient='horizontal').pack(fill='x', pady=8)

    ttk.Label(left, text='Mode:', style='Big.TLabel').pack(anchor='w')
    self.mode = tk.StringVar(value='edit')
    ttk.Radiobutton(
        left, text='Edit (move/rename/delete)', variable=self.mode,
        value='edit', style='Big.TRadiobutton'
    ).pack(anchor='w')
    ttk.Radiobutton(
        left, text='Edge (drag from node A to B)', variable=self.mode,
        value='edge', style='Big.TRadiobutton'
    ).pack(anchor='w')
    ttk.Radiobutton(
        left, text='Run (simulate algorithms)', variable=self.mode,
        value='run', style='Big.TRadiobutton'
    ).pack(anchor='w')

    ttk.Separator(left, orient='horizontal').pack(fill='x', pady=8)
    ttk.Label(left, text='Algorithm:', style='Big.TLabel').pack(anchor='w')
    self.algo = tk.StringVar(value='A*')
    ttk.Radiobutton(
        left, text="A*", variable=self.algo, value='A*',
        style='Big.TRadiobutton'
    ).pack(anchor='w')
    ttk.Radiobutton(
        left, text='Dijkstra', variable=self.algo, value='Dijkstra',
        style='Big.TRadiobutton'
    ).pack(anchor='w')
    ttk.Radiobutton(
        left, text='Bellman-Ford', variable=self.algo, value='Bellman-Ford',
        style='Big.TRadiobutton'
    ).pack(anchor='w')

    ttk.Label(left, text='Start node:', style='Big.TLabel').pack(anchor='w', pady=(8, 0))
    self.start_cb = ttk.Combobox(left, values=[], state='readonly', style='Big.TCombobox')
    self.start_cb.pack(fill='x')

    ttk.Label(left, text='Goal node:', style='Big.TLabel').pack(anchor='w', pady=(8, 0))
    self.goal_cb = ttk.Combobox(left, values=[], state='readonly', style='Big.TCombobox')
    self.goal_cb.pack(fill='x')

    ttk.Button(
        left, text='Start', style='Big.TButton',
        command=self.start_sim
    ).pack(fill='x', pady=(10, 4))

    ttk.Button(
        left, text='Step', style='Big.TButton',
        command=self.step_once
    ).pack(fill='x', pady=4)

    ttk.Button(
        left, text='Stop', style='Big.TButton',
        command=self.stop_sim
    ).pack(fill='x', pady=4)

    ttk.Button(
        left, text='Reset run', style='Big.TButton',
        command=self.reset_run
    ).pack(fill='x', pady=4)

    ttk.Separator(left, orient='horizontal').pack(fill='x', pady=8)

    ttk.Button(
        left, text='Rename selected', style='Big.TButton',
        command=self.rename_selected
    ).pack(fill='x', pady=4)

    ttk.Button(
        left, text='Delete selected', style='Big.TButton',
        command=self.delete_selected
    ).pack(fill='x', pady=4)

    ttk.Button(
        left, text='Edit edge weight', style='Big.TButton',
        command=self.edit_edge_weight_prompt
    ).pack(fill='x', pady=4)

    # debug: print parent
    ttk.Separator(left, orient='horizontal').pack(fill='x', pady=8)

    ttk.Button(
        left, text='Print parent (debug)', style='Big.TButton',
        command=self.print_parent_debug
    ).pack(fill='x', pady=4)

    # hide/disable goal when Dijkstra selected
    self.algo.trace('w', lambda *a: self.on_algo_change())
    self.on_algo_change()

    # =================== CANVAS (GRAPH) ===================
    # figure hơi to hơn chút
    self.fig, self.ax = plt.subplots(figsize=(9, 6))

    # ===== FIX SCALE CHO AXES (QUAN TRỌNG) =====
    self.ax.set_xlim(-10, 10)
    self.ax.set_ylim(-10, 10)
    self.ax.set_aspect('equal', adjustable='box')

    self.canvas = FigureCanvasTkAgg(self.fig, root)
    self.canvas.get_tk_widget().pack(side='right', fill='both', expand=True)

    self.canvas.mpl_connect('button_press_event', self.on_click)
    self.canvas.mpl_connect('button_release_event', self.on_release)
    self.canvas.mpl_connect('motion_notify_event', self.on_motion)

    root.bind('<Delete>', lambda e: self.delete_selected())
    root.bind('<Double-Button-1>', lambda e: self.on_double_click(e))

    self.draw()



