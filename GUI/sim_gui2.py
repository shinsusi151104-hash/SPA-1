import tkinter as tk
from routing_algorithms import Graph
from GUI.constants import NODE_PICK_R
from types import MethodType

import GUI.gui_layout as layout
import GUI.gui_fileio as fileio
import GUI.gui_edit as edit
import GUI.gui_events as events
import GUI.gui_simulation as simulation
import GUI.gui_draw as draw


class SimulatorGUI:
    def __init__(self, root):
        self.root = root
        self.graph = Graph()
        self.node_counter = 0

        self.selected_node = None
        self.selected_edge = None
        self.dragging_node = None
        self.edge_drag_start = None

        self.gen = None
        self.running = False

        self.NODE_PICK_R = NODE_PICK_R

        # === BIND ĐÚNG KIỂU METHOD ===
        self.build_layout = MethodType(layout.build_layout, self)

        # ===== edit / graph =====
        self.add_node_at_center = MethodType(edit.add_node_at_center, self)
        self.pick_node = MethodType(edit.pick_node, self)
        self.pick_edge = MethodType(edit.pick_edge, self)
        self.update_cbs = MethodType(edit.update_cbs, self)

        self.rename_selected = MethodType(edit.rename_selected, self)
        self.delete_selected = MethodType(edit.delete_selected, self)
        self.edit_edge_weight_prompt = MethodType(edit.edit_edge_weight_prompt, self)

        # dùng nội bộ
        self._new_name = MethodType(edit.new_name, self)
        self._edge_weight = MethodType(edit.edge_weight, self)

        # ===== file IO =====
        self.load_json = MethodType(fileio.load_json, self)
        self.save_json = MethodType(fileio.save_json, self)

        # ===== mouse / events =====
        self.on_click = MethodType(events.on_click, self)
        self.on_motion = MethodType(events.on_motion, self)
        self.on_release = MethodType(events.on_release, self)
        self.on_double_click = MethodType(events.on_double_click, self)

        # ===== simulation =====
        self.start_sim = MethodType(simulation.start_sim, self)
        self.step_once = MethodType(simulation.step_once, self)
        self.stop_sim = MethodType(simulation.stop_sim, self)
        self.reset_run = MethodType(simulation.reset_run, self)
        self.on_algo_change = MethodType(simulation.on_algo_change, self)
        self.print_parent_debug = MethodType(simulation.print_parent_debug, self)

        # thread loop (bắt buộc cho start_sim)
        self._run_loop = MethodType(simulation.run_loop, self)

        # ===== drawing =====
        self.draw = MethodType(draw.draw, self)
        self.draw_step = MethodType(draw.draw_step, self)

        # === GỌI LAYOUT ===
        self.build_layout(root)


if __name__ == '__main__':
    root = tk.Tk()
    app = SimulatorGUI(root)
    root.mainloop()
