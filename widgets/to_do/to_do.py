import tkinter as tk
from tkinter import scrolledtext, messagebox
from collections import deque
import re
import json
import os
from datetime import date, datetime, timedelta
import platform

# For Windows sound
if platform.system() == "Windows":
    import winsound

# ------------------ Constants ------------------
TASKS_FILE = "tasks.json"            # Persistent storage for all queues
DAILY_HYGIENE_TAG = "daily-hygiene"  # Tag for daily hygiene queue
COMPLETION_LOG = "completed_tasks.json"  # Log file for timestamped completions

# Daily hygiene default tasks
DAILY_HYGIENE_TASKS = [
    "Run broom.py to clear temporary files, caches, and backups",
    "Run backup.py to back up .env and config files",
    "Check Git status for uncommitted changes",
    "Stage and commit completed work",
    "Check for outdated Python packages and update if needed",
    "Archive old completed tasks if desired",
    "Review TaskQueueApp for leftover tasks from yesterday",
    "Move postponed tasks to today's queue",
    "Paste new tasks or project notes into TaskQueueApp with tags",
    "Clean project folder from unnecessary files",
    "Ensure virtual environment is activated",
    "Verify Python dependencies are installed",
    "Open editors/terminals in correct project root",
    "Clear desk of unrelated items",
    "Wipe keyboard, monitor, and peripherals",
    "Close unused applications",
    "Restart terminal or IDE if lagging",
    "Hydrate and stretch for 5 minutes",
    "Review current goals for the day",
    "Check TaskQueueApp for current and next 2 queued tasks"
]

# ------------------ Main App ------------------
class TaskQueueApp:
    """
    GUI-based Task Queue Application.
    Features:
        - Multiple task queues with tags
        - Daily hygiene queue reset each day
        - Submit tasks from clipboard or input
        - Complete/skip tasks with persistence
        - Timestamped log of completed tasks
        - 24h completion counter
    """
    def __init__(self, root):
        self.root = root
        self.root.title("Task Queue")
        self.root.geometry("750x550")
        self.root.configure(bg="#2b2b2b")

        # Fonts & Colors
        self.font_current = ("Segoe UI", 16, "bold")
        self.font_next = ("Segoe UI", 12)
        self.bg_color = "#2b2b2b"
        self.fg_color = "#ffffff"
        self.fg_gray = "#a0a0a0"
        self.btn_color = "#4caf50"
        self.btn_hover = "#45a049"

        # Task storage
        self.tasks_by_tag = {}   # {tag: deque([...])}
        self.current_tag = None
        self.dropdown_map = {}   # {label: tag}

        # Completion log storage
        self.completed_tasks = []  # list of {"task": str, "tag": str, "timestamp": str}

        # Load tasks and completions
        self.load_tasks()
        self.load_completed_tasks()

        # ------------------ Top Frame: Task Display ------------------
        top_frame = tk.Frame(root, bg=self.bg_color)
        top_frame.pack(padx=20, pady=10, fill="both", expand=True)

        self.current_task_var = tk.StringVar()
        tk.Label(top_frame, textvariable=self.current_task_var,
                 font=self.font_current, fg=self.fg_color, bg=self.bg_color,
                 wraplength=650, justify="left").pack(pady=(0,5))

        self.next_tasks_var = tk.StringVar()
        tk.Label(top_frame, textvariable=self.next_tasks_var,
                 font=self.font_next, fg=self.fg_gray, bg=self.bg_color,
                 wraplength=650, justify="left").pack(pady=(0,10))

        # ------------------ Middle Frame: Buttons & Dropdown ------------------
        middle_frame = tk.Frame(root, bg=self.bg_color)
        middle_frame.pack(padx=20, pady=5, fill="x")

        tags = self.get_tags()
        if tags:
            self.current_tag = self.dropdown_map[tags[0]]
            self.tag_var = tk.StringVar(value=tags[0])
        else:
            self.current_tag = None
            self.tag_var = tk.StringVar(value="default")

        self.tag_menu = tk.OptionMenu(middle_frame, self.tag_var, *tags, command=self.switch_tag)
        self.tag_menu.config(bg="#3b3b3b", fg="#ffffff", font=("Segoe UI", 10), width=20)
        self.tag_menu["menu"].config(bg="#3b3b3b", fg="#ffffff")
        self.tag_menu.pack(side="left", padx=5)

        # Buttons
        self.complete_btn = tk.Button(middle_frame, text="Complete Task", command=self.complete_task,
                                      bg=self.btn_color, fg="#ffffff", activebackground=self.btn_hover,
                                      font=("Segoe UI", 12), relief="flat", padx=10, pady=5)
        self.complete_btn.pack(side="left", padx=5)

        self.skip_btn = tk.Button(middle_frame, text="Skip Task", command=self.skip_task,
                                  bg="#ff9800", fg="#ffffff", activebackground="#f57c00",
                                  font=("Segoe UI", 12), relief="flat", padx=10, pady=5)
        self.skip_btn.pack(side="left", padx=5)

        tk.Button(middle_frame, text="Copy Current Task", command=self.copy_current_task,
                  bg="#2196f3", fg="#ffffff", activebackground="#1976d2",
                  font=("Segoe UI", 10), relief="flat", padx=10, pady=5).pack(side="left", padx=5)

        # ------------------ Bottom Frame: Text Input & Counters ------------------
        bottom_frame = tk.Frame(root, bg=self.bg_color)
        bottom_frame.pack(side="bottom", padx=20, pady=10, fill="x")

        # Task input area
        tk.Label(bottom_frame, text="Paste tasks here:", fg=self.fg_color, bg=self.bg_color).pack(anchor="w")
        self.text_input = scrolledtext.ScrolledText(bottom_frame, height=5, wrap=tk.WORD,
                                                    font=("Segoe UI", 10), bg="#3b3b3b",
                                                    fg="#ffffff", insertbackground="#ffffff")
        self.text_input.pack(fill="x", pady=5)
        self.text_input.bind("<Button-3>", self.paste_from_clipboard)

        tk.Button(bottom_frame, text="Submit Tasks", command=self.parse_tasks,
                  bg=self.btn_color, fg="#ffffff", activebackground=self.btn_hover,
                  font=("Segoe UI", 10), relief="flat", padx=10, pady=5).pack(pady=2)

        # Total tasks display
        self.total_tasks_var = tk.StringVar()
        total_label = tk.Label(bottom_frame, textvariable=self.total_tasks_var,
                               font=("Segoe UI", 10), fg=self.fg_gray, bg=self.bg_color)
        total_label.pack(anchor="e")

        # ------------------ Completion Counter ------------------
        self.completion_24h_var = tk.StringVar()
        completion_label = tk.Label(bottom_frame, textvariable=self.completion_24h_var,
                                    font=("Segoe UI", 10, "italic"), fg="#f0c040", bg=self.bg_color)
        completion_label.pack(anchor="w", pady=(5,0))
        self.update_completion_counter()

        # Initial display
        self.show_tasks()

    # ------------------ Persistence ------------------
    def save_tasks(self):
        """Save all tasks to JSON file."""
        serializable = {tag: list(q) for tag, q in self.tasks_by_tag.items()}
        with open(TASKS_FILE, "w") as f:
            json.dump(serializable, f, indent=2)

    def load_tasks(self):
        """Load tasks and reset daily hygiene if needed."""
        if os.path.exists(TASKS_FILE):
            with open(TASKS_FILE, "r") as f:
                data = json.load(f)
                self.tasks_by_tag = {tag: deque(tasks) for tag, tasks in data.items()}
        else:
            self.tasks_by_tag = {}

        # Daily hygiene reset
        today_str = date.today().isoformat()
        last_reset_file = "last_reset.txt"
        last_reset = None
        if os.path.exists(last_reset_file):
            with open(last_reset_file, "r") as f:
                last_reset = f.read().strip()
        if last_reset != today_str:
            self.tasks_by_tag[DAILY_HYGIENE_TAG] = deque(DAILY_HYGIENE_TASKS)
            with open(last_reset_file, "w") as f:
                f.write(today_str)
            self.save_tasks()

    def save_completed_tasks(self):
        """Save completed tasks log."""
        with open(COMPLETION_LOG, "w") as f:
            json.dump(self.completed_tasks, f, indent=2)

    def load_completed_tasks(self):
        """Load completed tasks log."""
        if os.path.exists(COMPLETION_LOG):
            with open(COMPLETION_LOG, "r") as f:
                self.completed_tasks = json.load(f)
        else:
            self.completed_tasks = []

    # ------------------ Helpers ------------------
    def get_tags(self):
        """Return list of dropdown labels with counts, daily hygiene first."""
        tags = list(self.tasks_by_tag.keys())
        if DAILY_HYGIENE_TAG in tags:
            tags.remove(DAILY_HYGIENE_TAG)
            tags.insert(0, DAILY_HYGIENE_TAG)
        self.dropdown_map = {}
        labels = []
        for tag in tags:
            label = f"{tag} ({len(self.tasks_by_tag[tag])})"
            labels.append(label)
            self.dropdown_map[label] = tag
        return labels

    def switch_tag(self, selected_label):
        """Switch current tag and refresh tasks."""
        if selected_label in self.dropdown_map:
            self.current_tag = self.dropdown_map[selected_label]
            self.tag_var.set(selected_label)
            self.show_tasks()

    def update_dropdown(self):
        """Update dropdown with latest labels and counts."""
        menu = self.tag_menu["menu"]
        menu.delete(0, "end")
        labels = self.get_tags()
        for lbl in labels:
            menu.add_command(label=lbl, command=lambda l=lbl: self.switch_tag(l))
        # Keep selection valid
        if self.current_tag:
            for lbl, tag in self.dropdown_map.items():
                if tag == self.current_tag:
                    self.tag_var.set(lbl)
                    break
        elif labels:
            self.current_tag = self.dropdown_map[labels[0]]
            self.tag_var.set(labels[0])

    def paste_from_clipboard(self, event):
        try:
            clipboard_text = self.root.clipboard_get()
            self.text_input.insert(tk.INSERT, clipboard_text)
        except tk.TclError:
            pass

    # ------------------ Task Parsing ------------------
    def parse_tasks(self):
        """Parse text input into tasks and write to JSON immediately."""
        raw_text = self.text_input.get("1.0", tk.END)
        lines = re.split(r"\n|;|\u2022", raw_text)

        for line in lines:
            line = line.strip()
            if not line:
                continue
            line = re.sub(r"^[\-\*\•\d\.\)]\s*", "", line)
            tag_match = re.search(r"!(\w+)", line)
            if tag_match:
                tag = f"!{tag_match.group(1)}"
                task_text = re.sub(r"!\w+", "", line).strip()
            else:
                tag = "!general"
                task_text = line
            if task_text:
                self.tasks_by_tag.setdefault(tag, deque()).append(task_text)

        self.text_input.delete("1.0", tk.END)
        self.save_tasks()        # 🔹 save immediately
        self.update_dropdown()   # 🔹 refresh dropdown
        self.show_tasks()

    # ------------------ Task Display ------------------
    def show_tasks(self):
        """Display current and next tasks, update total."""
        tasks = self.tasks_by_tag.get(self.current_tag, deque())
        if tasks:
            self.current_task_var.set(f"Current: {tasks[0]}")
            next_tasks = list(tasks)[1:3]
            self.next_tasks_var.set("Next:\n" + "\n".join(f"- {t}" for t in next_tasks) if next_tasks else "")
        else:
            self.current_task_var.set("No tasks in this queue!")
            self.next_tasks_var.set("")

        total = sum(len(q) for q in self.tasks_by_tag.values())
        self.total_tasks_var.set(f"Total tasks in all queues: {total}")

        self.update_completion_counter()

    # ------------------ Completion Counter ------------------
    def update_completion_counter(self):
        """Count tasks completed in the past 24 hours."""
        now = datetime.now()
        count_24h = sum(
            1 for entry in self.completed_tasks
            if datetime.fromisoformat(entry["timestamp"]) >= now - timedelta(days=1)
        )
        self.completion_24h_var.set(f"24h completions: {count_24h}")

    # ------------------ Button Actions ------------------
    def complete_task(self):
        tasks = self.tasks_by_tag.get(self.current_tag, deque())
        if tasks:
            confirm = messagebox.askyesno("Complete Task", "Are you sure you want to complete this task?")
            if confirm:
                task_text = tasks.popleft()
                # Add to completed tasks log with timestamp
                self.completed_tasks.append({
                    "task": task_text,
                    "tag": self.current_tag,
                    "timestamp": datetime.now().isoformat()
                })
                self.save_completed_tasks()  # persist log
                if not tasks:
                    del self.tasks_by_tag[self.current_tag]
                self.save_tasks()
                self.update_dropdown()
                self.show_tasks()

    def skip_task(self):
        tasks = self.tasks_by_tag.get(self.current_tag, deque())
        if tasks:
            tasks.append(tasks.popleft())
            self.save_tasks()
            self.show_tasks()

    def copy_current_task(self):
        tasks = self.tasks_by_tag.get(self.current_tag, deque())
        if tasks:
            self.root.clipboard_clear()
            self.root.clipboard_append(tasks[0])
            if platform.system() == "Windows":
                winsound.MessageBeep()
            else:
                self.root.bell()

# ------------------ Run App ------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = TaskQueueApp(root)
    root.mainloop()
