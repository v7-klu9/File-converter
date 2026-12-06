import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk


class MainView(tk.Tk):
    """Only draws the window. All decisions are made by the controller."""

    def __init__(self):
        super().__init__()
        self.title("File Converter")
        self.geometry("580x480")
        self.minsize(500, 440)
        self.controller = None
        self.op_var = tk.StringVar()
        self.opt_var = tk.StringVar()
        self.out_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Ready.")
        self._build()

    def bind_controller(self, controller):
        self.controller = controller

    # ---- layout
    def _build(self):
        pad = {"padx": 12, "pady": 6}

        ttk.Label(self, text="What do you want to do?").pack(anchor="w", **pad)
        self.op_box = ttk.Combobox(self, textvariable=self.op_var, state="readonly")
        self.op_box.pack(fill="x", padx=12)
        self.op_box.bind("<<ComboboxSelected>>", lambda e: self.controller.on_operation_changed())

        files = ttk.Frame(self)
        files.pack(fill="both", expand=True, **pad)
        self.listbox = tk.Listbox(files, selectmode="extended", height=8)
        self.listbox.pack(side="left", fill="both", expand=True)
        buttons = ttk.Frame(files)
        buttons.pack(side="left", fill="y", padx=(8, 0))
        for text, cmd in [("Add files...", lambda: self.controller.on_add_files()),
                          ("Remove", self._remove), ("Move up", lambda: self._move(-1)),
                          ("Move down", lambda: self._move(1)), ("Clear", self.clear_files)]:
            ttk.Button(buttons, text=text, command=cmd).pack(fill="x", pady=2)

        self.option_frame = ttk.Frame(self)
        self.option_label = ttk.Label(self.option_frame)
        self.option_label.pack(anchor="w")
        self.option_combo = ttk.Combobox(self.option_frame, textvariable=self.opt_var, state="readonly")
        self.option_entry = ttk.Entry(self.option_frame, textvariable=self.opt_var)

        self.out_label = ttk.Label(self, text="Save results in (empty = same folder as the first file):")
        self.out_label.pack(anchor="w", **pad)
        out = ttk.Frame(self)
        out.pack(fill="x", padx=12)
        ttk.Entry(out, textvariable=self.out_var).pack(side="left", fill="x", expand=True)
        ttk.Button(out, text="Browse...", command=self._browse).pack(side="left", padx=(8, 0))

        ttk.Button(self, text="Convert", command=lambda: self.controller.on_run()).pack(fill="x", **pad)
        ttk.Label(self, textvariable=self.status_var).pack(anchor="w", padx=12, pady=(0, 10))

    # ---- called by the controller
    def set_operations(self, names):
        self.op_box["values"] = names
        self.op_box.current(0)

    def show_operation(self, op):
        self.clear_files()
        self.option_frame.pack_forget()
        self.option_combo.pack_forget()
        self.option_entry.pack_forget()
        if not op.option_label:
            return
        self.option_label.config(text=op.option_label)
        widget = self.option_combo if op.choices else self.option_entry
        if op.choices:
            self.option_combo["values"] = op.choices
        widget.pack(fill="x")
        self.opt_var.set(op.default)
        self.option_frame.pack(fill="x", padx=12, before=self.out_label)

    def get_operation(self):
        return self.op_var.get()

    def get_option(self):
        return self.opt_var.get()

    def get_output_dir(self):
        return self.out_var.get().strip()

    def get_files(self):
        return list(self.listbox.get(0, "end"))

    def ask_files(self, filetypes):
        return self.tk.splitlist(filedialog.askopenfilenames(filetypes=filetypes))

    def add_files(self, paths):
        for p in paths:
            self.listbox.insert("end", p)

    def clear_files(self):
        self.listbox.delete(0, "end")

    def set_status(self, text):
        self.status_var.set(text)
        self.update_idletasks()

    def show_error(self, message):
        messagebox.showerror("Error", message)

    def show_done(self, outputs):
        shown = "\n".join(os.path.basename(p) for p in outputs[:8])
        more = f"\n... and {len(outputs) - 8} more" if len(outputs) > 8 else ""
        messagebox.showinfo("Done", f"Created in {os.path.dirname(outputs[0])}:\n\n{shown}{more}")

    # ---- small UI-only helpers
    def _browse(self):
        folder = filedialog.askdirectory()
        if folder:
            self.out_var.set(folder)

    def _remove(self):
        for i in reversed(self.listbox.curselection()):
            self.listbox.delete(i)

    def _move(self, step):
        selected = list(self.listbox.curselection())
        new_selection = []
        for i in (selected if step < 0 else reversed(selected)):
            j = i + step
            if 0 <= j < self.listbox.size() and j not in selected:
                text = self.listbox.get(i)
                self.listbox.delete(i)
                self.listbox.insert(j, text)
                new_selection.append(j)
            else:
                new_selection.append(i)
        self.listbox.selection_clear(0, "end")
        for i in new_selection:
            self.listbox.selection_set(i)
