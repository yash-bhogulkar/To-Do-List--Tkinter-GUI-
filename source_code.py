import tkinter as tk
from tkinter import ttk, messagebox
import json
from pathlib import Path

DATA_FILE = Path(__file__).with_name("todo_data.json")

class TodoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("To-Do List")
        self.root.geometry("620x500")
        self.root.minsize(560, 420)

        self.tasks = []
        self.selected_index = None

        self._build_ui()
        self.load_tasks()
        self.refresh_list()

    def _build_ui(self):
        main = ttk.Frame(self.root, padding=12)
        main.pack(fill="both", expand=True)

        title = ttk.Label(main, text="To-Do List", font=("Segoe UI", 18, "bold"))
        title.pack(anchor="w", pady=(0, 10))

        entry_frame = ttk.Frame(main)
        entry_frame.pack(fill="x", pady=(0, 10))

        self.task_var = tk.StringVar()
        self.entry = ttk.Entry(entry_frame, textvariable=self.task_var)
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda e: self.add_task())

        ttk.Button(entry_frame, text="Add Task", command=self.add_task).pack(side="left", padx=(8, 0))

        list_frame = ttk.Frame(main)
        list_frame.pack(fill="both", expand=True)

        self.listbox = tk.Listbox(list_frame, selectmode=tk.SINGLE, activestyle="dotbox")
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scrollbar.set)
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.listbox.bind("<<ListboxSelect>>", self.on_select)

        button_frame = ttk.Frame(main)
        button_frame.pack(fill="x", pady=10)

        ttk.Button(button_frame, text="Mark Done", command=self.mark_done).pack(side="left")
        ttk.Button(button_frame, text="Delete", command=self.delete_task).pack(side="left", padx=8)
        ttk.Button(button_frame, text="Clear Completed", command=self.clear_completed).pack(side="left", padx=8)
        ttk.Button(button_frame, text="Save", command=self.save_tasks).pack(side="right")

        self.status_var = tk.StringVar(value="Ready")
        status = ttk.Label(main, textvariable=self.status_var, relief="sunken", anchor="w")
        status.pack(fill="x", side="bottom")

    def add_task(self):
        task = self.task_var.get().strip()
        if not task:
            messagebox.showwarning("Empty Task", "Please enter a task.")
            return
        self.tasks.append({"text": task, "done": False})
        self.task_var.set("")
        self.refresh_list()
        self.save_tasks()
        self.status_var.set("Task added.")

    def on_select(self, event=None):
        sel = self.listbox.curselection()
        self.selected_index = sel[0] if sel else None

    def mark_done(self):
        if self.selected_index is None:
            messagebox.showinfo("Select Task", "Please select a task first.")
            return
        self.tasks[self.selected_index]["done"] = not self.tasks[self.selected_index]["done"]
        self.refresh_list()
        self.save_tasks()
        self.status_var.set("Task updated.")

    def delete_task(self):
        if self.selected_index is None:
            messagebox.showinfo("Select Task", "Please select a task first.")
            return
        del self.tasks[self.selected_index]
        self.selected_index = None
        self.refresh_list()
        self.save_tasks()
        self.status_var.set("Task deleted.")

    def clear_completed(self):
        self.tasks = [t for t in self.tasks if not t["done"]]
        self.selected_index = None
        self.refresh_list()
        self.save_tasks()
        self.status_var.set("Completed tasks cleared.")

    def refresh_list(self):
        self.listbox.delete(0, tk.END)
        for task in self.tasks:
            prefix = "✓ " if task["done"] else "• "
            self.listbox.insert(tk.END, prefix + task["text"])
        if self.selected_index is not None and self.selected_index < self.listbox.size():
            self.listbox.select_set(self.selected_index)

    def save_tasks(self):
        try:
            with open(DATA_FILE, "w", encoding="utf-8") as f:
                json.dump(self.tasks, f, indent=2)
        except Exception as e:
            messagebox.showerror("Save Error", str(e))

    def load_tasks(self):
        if DATA_FILE.exists():
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.tasks = json.load(f)
            except Exception:
                self.tasks = []

if __name__ == "__main__":
    root = tk.Tk()
    try:
        style = ttk.Style()
        style.theme_use("clam")
    except Exception:
        pass
    TodoApp(root)
    root.mainloop()