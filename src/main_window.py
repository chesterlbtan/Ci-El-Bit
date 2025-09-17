import os
import tkinter as tk
from tkinter import filedialog, ttk
import tkinter.font as tkf
from gui.subctrls import TreeViewFrame, ResultsHitsFrame

import search_engine

class MainWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Ci-El Bit [Python]")
        # Set the initial size of the main window
        self.geometry("800x400")
        self.minsize(800, 400)  # Set minimum size to prevent resizing below this size
        # Variables to store input values
        self.file_name = tk.StringVar()
        self.containing_text = tk.StringVar()
        self.folder_path = tk.StringVar()
        self.subfolders = tk.BooleanVar()
        self.text_case_sensitivity = False
        self.create_widgets()

    def create_widgets(self):
        # ----- Create Notebook (Tabs) -----
        notebook = ttk.Notebook(self, height=125)  # Set fixed height in pixels
        notebook.pack(fill='x')

        # ----- Create Results pane -----
        results_frame = tk.PanedWindow(self, orient=tk.HORIZONTAL, borderwidth=2)
        results_frame.pack(expand=True, fill='both')
        left = ttk.Frame(results_frame, width=400, relief='sunken')
        right = ttk.Frame(results_frame, width=400, relief='sunken')
        left.pack(expand=True, fill='both')
        right.pack(expand=True, fill='both')
        results_frame.add(left)
        results_frame.add(right)
        self.update_idletasks()  # Ensure the frames are sized correctly
        results_frame.sash_place(0, 400, 0)  # Set initial sash position

        # ----- Create Main Frame -----
        main_frame = ttk.Frame(self)
        notebook.add(main_frame, text="Main")

        # Configure grid to make components resize properly
        main_frame.grid_rowconfigure(0, weight=0)
        main_frame.grid_rowconfigure(1, weight=0)
        main_frame.grid_rowconfigure(2, weight=0)
        main_frame.grid_rowconfigure(3, weight=0)
        main_frame.grid_rowconfigure(4, weight=0) # Space row to push inputs to the top
        main_frame.grid_columnconfigure(1, weight=1)

        # ----- Create Bordered Section -----
        border_frame = ttk.Frame(main_frame, borderwidth=2, relief='groove')
        border_frame.grid(row=0, column=0, rowspan=3, columnspan=4, padx=10, pady=10, sticky='new')
        border_frame.grid_columnconfigure(1, weight=1)

        self.case_insensitive_img = tk.PhotoImage(file="case-insensitive.png", height=16, width=16)
        self.case_sensitive_img = tk.PhotoImage(file="case-sensitive.png", height=16, width=16)

        # ----- Create input fields -----
        # Create file name input
        tk.Label(border_frame, text="File Name:").grid(row=0, column=0, padx=5, pady=5, sticky='nw')
        tk.Entry(border_frame, textvariable=self.file_name, width=80).grid(row=0, column=1, columnspan=2, padx=5, pady=5, sticky='new')
        # Buttons to start search
        tk.Button(main_frame, text="Start", command=self.on_search, width=12).grid(row=0, column=4, padx=5, pady=5, sticky='w')

        # Create containing text input
        tk.Label(border_frame, text="Containing Text:").grid(row=1, column=0, padx=5, pady=5, sticky='nw')
        tk.Entry(border_frame, textvariable=self.containing_text, width=80).grid(row=1, column=1, columnspan=2, padx=5, pady=5, sticky='new')
        self.text_case_sensitivity_btn = tk.Button(border_frame, image=self.case_insensitive_img, compound='left',
                                                   command=self.toggle_case_sensitivity)
        self.text_case_sensitivity_btn.grid(row=1, column=3, padx=5, pady=5, sticky='w')
        # Buttons to start search
        tk.Button(main_frame, text="Stop", command=self.on_search, width=12).grid(row=1, column=4, padx=5, pady=5, sticky='w')

        # Create folder path input
        tk.Label(border_frame, text="Folder Path:").grid(row=2, column=0, padx=5, pady=5, sticky='nw')
        tk.Entry(border_frame, textvariable=self.folder_path).grid(row=2, column=1, padx=5, pady=5, sticky='new')
        tk.Checkbutton(border_frame, text="Subfolders", variable=self.subfolders).grid(row=2, column=2, sticky='w')
        tk.Button(border_frame, text="Browse", command=self.browse_folder).grid(row=2, column=3, padx=5, pady=5, sticky='w')
        # Space row to push inputs to the top
        tk.Label(main_frame, text="", height=1).grid(row=4, column=0)

        # ----- Create Options Frame -----
        options_frame = ttk.Frame(self)
        notebook.add(options_frame, text="Options")

        # Create options for search type
        tk.Label(options_frame, text="Search Type:").grid(row=0, column=0)

        # ----- Results: files and directory -----
        self.tree_view_frame = TreeViewFrame(left)
        # self.tree_view_frame.pack(expand=True, fill='both')
        # self.file_tree = ttk.Treeview(left,
        #                               columns=("File Name", "Location", "Size", "Hits", "Type", "Modified", "Created", "Last Accessed"),
        #                               show='headings')
        # # self.file_tree.grid(row=0, column=0, sticky='nsew')
        # self.file_tree.pack(expand=True, fill='both')
        # self.file_tree.heading("File Name", text=" File Name", anchor='w')
        # self.file_tree.heading("Location", text=" Location", anchor='w')
        # self.file_tree.heading("Size", text=" Size", anchor='w')
        # self.file_tree.heading("Hits", text=" Hits", anchor='w')
        # self.file_tree.heading("Type", text=" Type", anchor='w')
        # self.file_tree.heading("Modified", text=" Modified", anchor='w')
        # self.file_tree.heading("Created", text=" Created", anchor='w')
        # self.file_tree.heading("Last Accessed", text=" Last Accessed", anchor='w')
        # self.file_tree.column("File Name", width=170, stretch=False)
        # self.file_tree.column("Location", width=220, stretch=False)
        # self.file_tree.column("Size", width=50, stretch=False, anchor='e')
        # self.file_tree.column("Hits", width=40, stretch=False)
        # self.file_tree.column("Type", width=50, stretch=False)
        # self.file_tree.column("Modified", width=120, stretch=False)
        # self.file_tree.column("Created", width=120, stretch=False)
        # self.file_tree.column("Last Accessed", width=120, stretch=False)
        # h_scroll = tk.Scrollbar(left, orient="horizontal", width=20, command=self.file_tree.xview)
        # # h_scroll.grid(row=1, column=0, sticky='sew')
        # h_scroll.pack(side='bottom', fill='x', expand=False)
        # self.file_tree.configure(xscrollcommand=h_scroll.set)

        # ----- Results: Summary -----
        result_notebk = ttk.Notebook(right)
        result_notebk.pack(expand=True, fill='both')
        self.summary_tab = ResultsSummaryFrame(result_notebk)
        result_notebk.add(self.summary_tab, text="Summary")

        self.hits_tab = ResultsHitsFrame(result_notebk)
        result_notebk.add(self.hits_tab, text="Hits")
        # make sure to add events to the tree view
        self.tree_view_frame.events_trigger.append(self.hits_tab.update_summary)
        reports = ttk.Frame(result_notebk)
        result_notebk.add(reports, text="Reports")

    def browse_folder(self):
        self.folder_path.set(filedialog.askdirectory())
    
    def toggle_case_sensitivity(self):
        self.text_case_sensitivity = not self.text_case_sensitivity
        if self.text_case_sensitivity:
            self.text_case_sensitivity_btn.config(image=self.case_sensitive_img)
        else:
            self.text_case_sensitivity_btn.config(image=self.case_insensitive_img)

    def on_search(self):
        # Validate inputs
        if not self.file_name.get() and not self.containing_text.get():
            raise ValueError("At least one of 'file_name' or 'containing_text' must be provided.")
        if not self.folder_path.get():
            raise ValueError("Folder path cannot be empty.")
        
        # print out the inputs to start_search
        print(f"File Name: {self.file_name.get()}")
        print(f"Containing Text: {self.containing_text.get()}")
        print(f"Folder Path: {self.folder_path.get()}")
        print(f"Subfolders: {self.subfolders.get()}")

        # Call the search engine with the parameters
        results = search_engine.start_search(
            file_string=self.file_name.get(),
            containing_text=self.containing_text.get(),
            folder_path=self.folder_path.get(),
            file_case=self.text_case_sensitivity,
            subfolders=self.subfolders.get()
        )

        # Process the results (this is just a placeholder)
        # print("Search results:", results)

        # Update the summary frame with results
        self.tree_view_frame.update_data(results, search_term=self.containing_text.get())
        self.summary_tab.update_summary(results)
        # self.update_treeview(results)


class ResultsSummaryFrame(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.create_widgets()

    def create_widgets(self):
        # Create widgets for displaying summary results
        tk.Label(self, text="Search Statistics", font=tkf.Font(weight="bold", underline=1)).grid(row=0, column=0, columnspan=2, padx=5, pady=15, sticky='nw')
        
        # Statistics labels and values
        tk.Label(self, text="Found:").grid(row=1, column=0, padx=5, pady=5, sticky='w')
        self.file_count = tk.Label(self, text="0 items (0.00 KB)")
        self.file_count.grid(row=1, column=1, padx=5, pady=5, sticky='w')

        tk.Label(self, text="Text:").grid(row=2, column=0, padx=5, pady=5, sticky='w')
        self.hit_count = tk.Label(self, text="0 hits")
        self.hit_count.grid(row=2, column=1, padx=5, pady=5, sticky='w')

    def update_summary(self, results: list):
        """
        Update the summary statistics with the provided results.
        """
        # Get the number of files
        file_count = len(results)
        # Calculate file sizes in kilobytes
        file_sizes_kb = [item.size_kb for item in results]
        # Calculate the hit count
        hit_count = 0
        for item in results:
            hit_count += sum(hit["hits"] for hit in item.hits)
        self.file_count.config(text=f"{file_count} items ({sum(file_sizes_kb):.2f} KB)")
        self.hit_count.config(text=f"{hit_count} hits")


if __name__ == "__main__":
    app = MainWindow()
    app.mainloop()
