import os
import tkinter as tk
from tkinter import ttk
import tkinter.font as tkf
from search_engine import SearchResultItem

class TreeViewFrame(ttk.Frame):
    """
    A frame that contains a Treeview widget for displaying search results.
    """
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.create_widgets()
        self.tree_item_map = {}
        self.events_trigger = []

    def create_widgets(self):
        # Create a Treeview widget
        self.file_tree = ttk.Treeview(self.parent, columns=("File Name", "Location", "Size", "Hits", "Type", "Modified", "Created", "Last Accessed"), show='headings')
        self.file_tree.pack(fill=tk.BOTH, expand=True)

        # Define headings and column widths
        self.file_tree.heading("File Name", text="File Name", anchor='w')
        self.file_tree.heading("Location", text="Location", anchor='w')
        self.file_tree.heading("Size", text="Size (KB)", anchor='e')
        self.file_tree.heading("Hits", text="Hits", anchor='center')
        self.file_tree.heading("Type", text="Type", anchor='center')
        self.file_tree.heading("Modified", text="Modified", anchor='w')
        self.file_tree.heading("Created", text="Created", anchor='w')
        self.file_tree.heading("Last Accessed", text="Last Accessed", anchor='w')

        # Set column widths
        self.file_tree.column("File Name", width=170, stretch=False)
        self.file_tree.column("Location", width=220, stretch=False)
        self.file_tree.column("Size", width=50, stretch=False, anchor='e')
        self.file_tree.column("Hits", width=40, stretch=False)
        self.file_tree.column("Type", width=50, stretch=False)
        self.file_tree.column("Modified", width=120, stretch=False)
        self.file_tree.column("Created", width=120, stretch=False)

        # Add horizontal scrollbar
        h_scroll = tk.Scrollbar(self.parent, orient="horizontal", width=20, command=self.file_tree.xview)
        # h_scroll.grid(row=1, column=0, sticky='sew')
        h_scroll.pack(side='bottom', fill='x', expand=False)
        self.file_tree.configure(xscrollcommand=h_scroll.set)

        # Add event bindings
        self.file_tree.bind("<<TreeviewSelect>>", self.on_tree_item_selected)
    
    def update_data(self, results: dict, search_term: str = None):
        """
        Update the Treeview with the search results.
        """
        if search_term:
            self.search_term = search_term

        # Clear existing entries
        for item in self.file_tree.get_children():
            self.file_tree.delete(item)
        
        # Insert new entries
        for item in results:
            hits = sum(hit["hits"] for hit in item.hits)
            tree_item = self.file_tree.insert("", "end", values=(item.file_name, item.directory, f"{item.size_kb:.2f} KB", hits, "", "", "", ""))
            self.tree_item_map[tree_item] = item
    
    def on_tree_item_selected(self, event):
        """
        Handle the selection of a tree item.
        """
        selected_item = self.file_tree.selection()
        if selected_item:
            item = self.tree_item_map.get(selected_item[0])
            if item:
                # Here you can handle the selected item, e.g., display its details
                print(f"Selected item: {item.file_full_name}, Hits: {len(item.hits)}")
                for ctrl in self.events_trigger:
                    ctrl(item, search_term=self.search_term)
    
    def add_event_trigger(self, ctrl):
        """
        Add an event trigger for the specified event name.
        """
        self.events_trigger.append(ctrl)


class ResultsHitsFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.line_nums = []
        self.line_texts = []
        self.create_widgets()

    def create_widgets(self):
        # Create a canvas first then a frame inside it
        self.canvas = tk.Canvas(self)
        self.canvas.grid(row=0, column=0, sticky='nsew')

        # Add vertical scrollbar
        v_scroll = tk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        v_scroll.grid(row=0, column=1, sticky='ns')
        # Add horizontal scrollbar
        h_scroll = tk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        h_scroll.grid(row=1, column=0, sticky='ew')
        self.canvas.configure(xscrollcommand=h_scroll.set, yscrollcommand=v_scroll.set)

        # Create a frame inside the canvas
        self.frame = ttk.Frame(self.canvas)
        self.canvas.create_window((0, 0), window=self.frame, anchor="nw")

        # Bind mousewheel to canvas and frame
        self.canvas.bind("<Enter>", lambda e: self._bind_mousewheel())
        self.canvas.bind("<Leave>", lambda e: self._unbind_mousewheel())
        # self.frame.bind("<Enter>", lambda e: self._on_mousewheel())
        # self.frame.bind("<Leave>", lambda e: self._unbind_mousewheel())

        # Make the grid expand properly
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Update scrollregion when the frame changes size
        self.frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))

        # Create widgets for displaying summary results
        self.file_text = tk.Label(self.frame, text="Hits", font=tkf.Font(weight="bold", underline=1))
        self.file_text.grid(row=0, column=0, columnspan=2, padx=5, pady=5, sticky='nw')

        # empty section?
        line_num_label = tk.Label(self.frame, text="")
        line_num_label.grid(row=1, column=0, padx=5, pady=2, sticky='w')
        line_text_label = tk.Label(self.frame, text="No file selected.")
        line_text_label.grid(row=1, column=1, padx=5, pady=2, sticky='w')
        self.line_nums.append(line_num_label)
        self.line_texts.append(line_text_label)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1*(event.delta/120)), "units")

    def _bind_mousewheel(self):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _unbind_mousewheel(self):
        self.canvas.unbind_all("<MouseWheel>")

    def update_summary(self, result: SearchResultItem, search_term: str = None):
        """
        Update the summary statistics with the provided result.
        """
        # Reset few controls before updating
        self.canvas.yview_moveto(0)  # Reset vertical scroll to top
        self.canvas.xview_moveto(0)  # Reset horizontal scroll to left

        # Update self.file_text with the file name
        self.file_text.config(text=f"Hits in {result.file_full_name} ({result.size_kb:.1f} KB)")

        # Clear previous line numbers and texts
        for label in self.line_nums:
            label.destroy()
        for label in self.line_texts:
            label.destroy()
        self.line_nums.clear()
        self.line_texts.clear()

        # for each hit in the result, create a label and add it to the frame
        for hits_dict in result.hits:
            line_num = hits_dict["line_number"]
            line_content = hits_dict["line_content"]
            # print(f"Hit in {result.file_full_name} at line {line_num}: {line_content} (Hits: {hits})")
            # Create labels for line number
            line_num_label = tk.Label(self.frame, text=f"{line_num}")
            line_num_label.grid(row=len(self.line_nums) + 1, column=0, padx=5, pady=2, sticky='w')
            self.line_nums.append(line_num_label)

            # Create text for line content
            line_text_label = tk.Text(self.frame, height=1, wrap='none', borderwidth=0)
            line_text_label.grid(row=len(self.line_nums), column=1, padx=5, pady=2, sticky='ew')
            line_text_label.insert('1.0', line_content)
            line_text_label.config(state='disabled') # Make it read-only
            if search_term:
                start_idx = '1.0'
                while True:
                    start_idx = line_text_label.search(search_term, start_idx, nocase=1, stopindex=tk.END)
                    if not start_idx:
                        break
                    end_idx = f"{start_idx}+{len(search_term)}c"
                    line_text_label.tag_add('highlight', start_idx, end_idx)
                    line_text_label.tag_config('highlight', background='orange', foreground='blue')
                    start_idx = end_idx
            self.line_texts.append(line_text_label)

        # # Calculate file sizes in kilobytes
        # file_sizes_kb = [item.size_kb for item in results]
        # # Calculate the hit count
        # hit_count = 0
        # for item in results:
        #     hit_count += sum(hit["hits"] for hit in item.hits)
        # self.file_count.config(text=f"{file_count} items ({sum(file_sizes_kb):.2f} KB)")
        # self.hit_count.config(text=f"{hit_count} hits")

