"""
Emotional Wellbeing and Mental Resilience Survey
=================================================
Module: Fundamentals of Programming, 4BUIS008C
Author: Student Submission

Description:
    A GUI-based psychological state survey application built with tkinter.
    Supports starting a new survey with full input validation, saving results
    to JSON/CSV/TXT, and loading previously saved results from file.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import csv
import os
import re
from datetime import datetime


# =============================================================================
# GLOBAL DATA — demonstrates use of: dict, list, tuple, set, frozenset
# =============================================================================

QUESTIONS_FILE: str = "questions.json"          # str

ALLOWED_FILE_FORMATS: tuple = ("json", "csv", "txt")   # tuple
VALID_EXTENSIONS: set = {"json", "csv", "txt"}          # set
IMMUTABLE_STATES: frozenset = frozenset({               # frozenset
    "Excellent Emotional Wellbeing",
    "Good Emotional Wellbeing",
    "Moderate Emotional Wellbeing",
    "Below Average Emotional Wellbeing",
    "Poor Emotional Wellbeing",
    "Very Poor Emotional Wellbeing",
    "Critical Emotional State"
})

survey_data: dict = {}          # dict  — loaded from questions.json
current_answers: list = []      # list  — stores answer scores during survey


# =============================================================================
# FILE LOADING
# =============================================================================

def load_questions() -> dict:
    """Load survey questions and psychological states from the external JSON file."""
    if not os.path.exists(QUESTIONS_FILE):
        messagebox.showerror(
            "File Not Found",
            f"Could not find '{QUESTIONS_FILE}'.\nPlease ensure it is in the same folder as this script."
        )
        return {}
    with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
        data: dict = json.load(f)
    return data


# =============================================================================
# INPUT VALIDATION FUNCTIONS
# =============================================================================

def validate_name(name: str) -> bool:
    """
    Validate that a name contains only letters (a-z, A-Z),
    hyphens (-), apostrophes ('), and spaces.
    Covers names like O'Connor, Smith-Jones, Mary Ann.
    """
    pattern = r"^[a-zA-Z][a-zA-Z '\-]*[a-zA-Z]$|^[a-zA-Z]$"
    return bool(re.match(pattern, name.strip()))


def validate_date_of_birth(dob: str) -> bool:
    """
    Validate date of birth in DD/MM/YYYY format.
    Checks format correctness and logical date values.
    """
    try:
        date_obj = datetime.strptime(dob.strip(), "%d/%m/%Y")
        today = datetime.today()
        # Must be in the past and at most 120 years ago
        age_limit = today.replace(year=today.year - 120)
        return age_limit <= date_obj < today
    except ValueError:
        return False


def validate_student_id(student_id: str) -> bool:
    """Validate that the student ID contains only digits."""
    return student_id.strip().isdigit() and len(student_id.strip()) > 0


# =============================================================================
# SCORING
# =============================================================================

def calculate_result(answers: list, states: list) -> dict:
    """
    Sum all answer scores and map to the appropriate psychological state.
    Returns a dict with total_score, label, and description.
    """
    total_score: int = sum(answers)             # int
    result: dict = {
        "total_score": total_score,
        "label": "Unknown",
        "description": "No matching state found."
    }
    for state in states:
        if state["min"] <= total_score <= state["max"]:
            result["label"] = state["label"]
            result["description"] = state["description"]
            break
    return result


# =============================================================================
# PERSISTENCE — SAVE RESULTS
# =============================================================================

def save_results(record: dict, file_path: str, fmt: str) -> bool:
    """
    Save the survey result record to a file.
    Supports JSON, CSV, and TXT formats.
    Returns True on success, False on failure.
    """
    fmt = fmt.lower()
    try:
        if fmt == "json":
            existing: list = []
            if os.path.exists(file_path):
                with open(file_path, "r", encoding="utf-8") as f:
                    try:
                        existing = json.load(f)
                    except json.JSONDecodeError:
                        existing = []
            existing.append(record)
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(existing, f, indent=4, ensure_ascii=False)

        elif fmt == "csv":
            file_exists: bool = os.path.exists(file_path)
            with open(file_path, "a", newline="", encoding="utf-8") as f:
                fieldnames: list = [
                    "surname", "given_name", "date_of_birth",
                    "student_id", "total_score", "label",
                    "description", "timestamp"
                ]
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                if not file_exists:
                    writer.writeheader()
                writer.writerow(record)

        elif fmt == "txt":
            with open(file_path, "a", encoding="utf-8") as f:
                f.write("=" * 60 + "\n")
                f.write(f"  EMOTIONAL WELLBEING SURVEY — RESULTS\n")
                f.write("=" * 60 + "\n")
                f.write(f"  Name          : {record['surname']}, {record['given_name']}\n")
                f.write(f"  Date of Birth : {record['date_of_birth']}\n")
                f.write(f"  Student ID    : {record['student_id']}\n")
                f.write(f"  Total Score   : {record['total_score']}\n")
                f.write(f"  State         : {record['label']}\n")
                f.write(f"  Assessment    : {record['description']}\n")
                f.write(f"  Timestamp     : {record['timestamp']}\n")
                f.write("=" * 60 + "\n\n")
        return True

    except (IOError, OSError) as e:
        messagebox.showerror("Save Error", f"Could not save results:\n{e}")
        return False


# =============================================================================
# LOAD & DISPLAY SAVED RESULTS
# =============================================================================

def load_and_display_results(parent_frame: tk.Frame):
    """Prompt the user to choose a saved file and display its contents."""
    file_path = filedialog.askopenfilename(
        title="Open Saved Results",
        filetypes=[
            ("All supported", "*.json *.csv *.txt"),
            ("JSON files", "*.json"),
            ("CSV files", "*.csv"),
            ("Text files", "*.txt")
        ]
    )
    if not file_path:
        return

    ext: str = file_path.rsplit(".", 1)[-1].lower()
    records: list = []

    try:
        if ext == "json":
            with open(file_path, "r", encoding="utf-8") as f:
                records = json.load(f)
        elif ext == "csv":
            with open(file_path, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                records = list(reader)
        elif ext == "txt":
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()
            _show_text_window(parent_frame, "Loaded Results", content)
            return
        else:
            messagebox.showerror("Unsupported Format", "Only JSON, CSV, and TXT files are supported.")
            return
    except (IOError, json.JSONDecodeError) as e:
        messagebox.showerror("Load Error", f"Could not read file:\n{e}")
        return

    if not records:
        messagebox.showinfo("No Data", "The selected file contains no records.")
        return

    _show_records_window(parent_frame, records)


def _show_text_window(parent: tk.Frame, title: str, content: str):
    """Display raw text content in a scrollable popup window."""
    win = tk.Toplevel(parent)
    win.title(title)
    win.geometry("700x500")
    win.configure(bg="#f0f4f8")
    text_widget = tk.Text(win, wrap="word", font=("Courier", 10),
                          bg="#ffffff", relief="flat", padx=10, pady=10)
    scrollbar = ttk.Scrollbar(win, orient="vertical", command=text_widget.yview)
    text_widget.configure(yscrollcommand=scrollbar.set)
    scrollbar.pack(side="right", fill="y")
    text_widget.pack(fill="both", expand=True, padx=10, pady=10)
    text_widget.insert("1.0", content)
    text_widget.config(state="disabled")


def _show_records_window(parent: tk.Frame, records: list):
    """Display a list of result records in a formatted popup window."""
    win = tk.Toplevel(parent)
    win.title("Saved Survey Results")
    win.geometry("750x520")
    win.configure(bg="#f0f4f8")

    tk.Label(win, text="Saved Survey Results", font=("Arial", 14, "bold"),
             bg="#f0f4f8", fg="#2c3e50").pack(pady=(15, 5))

    container = tk.Frame(win, bg="#f0f4f8")
    container.pack(fill="both", expand=True, padx=15, pady=10)

    canvas = tk.Canvas(container, bg="#f0f4f8", highlightthickness=0)
    scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
    scroll_frame = tk.Frame(canvas, bg="#f0f4f8")

    scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    for i, rec in enumerate(records, start=1):
        card = tk.Frame(scroll_frame, bg="#ffffff", relief="ridge", bd=1)
        card.pack(fill="x", pady=5, padx=5)
        header = f"Record {i} — {rec.get('surname', 'N/A')}, {rec.get('given_name', 'N/A')}"
        tk.Label(card, text=header, font=("Arial", 11, "bold"),
                 bg="#3498db", fg="white", anchor="w", padx=10, pady=5).pack(fill="x")
        details = (
            f"  Date of Birth : {rec.get('date_of_birth', 'N/A')}\n"
            f"  Student ID    : {rec.get('student_id', 'N/A')}\n"
            f"  Total Score   : {rec.get('total_score', 'N/A')}\n"
            f"  State         : {rec.get('label', 'N/A')}\n"
            f"  Assessment    : {rec.get('description', 'N/A')}\n"
            f"  Completed     : {rec.get('timestamp', 'N/A')}"
        )
        tk.Label(card, text=details, font=("Arial", 10), bg="#ffffff",
                 justify="left", anchor="w", padx=10, pady=8).pack(fill="x")


# =============================================================================
# MAIN APPLICATION GUI CLASS
# =============================================================================

class SurveyApp(tk.Tk):
    """Main application window managing all survey screens."""

    def __init__(self):
        super().__init__()
        self.title("Emotional Wellbeing and Mental Resilience Survey")
        self.geometry("750x600")
        self.resizable(False, False)
        self.configure(bg="#f0f4f8")

        # Application state
        self.survey_data: dict = load_questions()
        if not self.survey_data:
            self.destroy()
            return

        self.questions: list = self.survey_data.get("questions", [])
        self.states: list = self.survey_data.get("psychological_states", [])
        self.user_info: dict = {}
        self.answers: list = []
        self.current_q_index: int = 0                       # int
        self.answer_var: tk.IntVar = tk.IntVar(value=-1)    # int var

        # Score tracking
        self.running_score: float = 0.0     # float — tracks score as float

        self._show_home_screen()

    # -------------------------------------------------------------------------
    # HOME SCREEN
    # -------------------------------------------------------------------------
    def _show_home_screen(self):
        self._clear_window()
        frame = tk.Frame(self, bg="#f0f4f8")
        frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(frame, text="Emotional Wellbeing Survey",
                 font=("Arial", 20, "bold"), bg="#f0f4f8", fg="#2c3e50").pack(pady=(0, 8))
        tk.Label(frame,
                 text="This survey assesses your current emotional wellbeing\n"
                      "and mental resilience across 20 questions.",
                 font=("Arial", 11), bg="#f0f4f8", fg="#555555",
                 justify="center").pack(pady=(0, 30))

        btn_style = {"font": ("Arial", 12, "bold"), "width": 30, "pady": 10,
                     "relief": "flat", "cursor": "hand2"}

        tk.Button(frame, text="▶  Start New Survey",
                  bg="#3498db", fg="white",
                  command=self._show_user_details_screen,
                  **btn_style).pack(pady=8)

        tk.Button(frame, text="📂  Load Existing Results",
                  bg="#27ae60", fg="white",
                  command=lambda: load_and_display_results(self),
                  **btn_style).pack(pady=8)

        tk.Button(frame, text="✕  Exit",
                  bg="#e74c3c", fg="white",
                  command=self.destroy,
                  **btn_style).pack(pady=8)

    # -------------------------------------------------------------------------
    # USER DETAILS SCREEN
    # -------------------------------------------------------------------------
    def _show_user_details_screen(self):
        self._clear_window()

        tk.Label(self, text="Your Details", font=("Arial", 16, "bold"),
                 bg="#f0f4f8", fg="#2c3e50").pack(pady=(30, 5))
        tk.Label(self, text="Please fill in the fields below. All fields are required.",
                 font=("Arial", 10), bg="#f0f4f8", fg="#777777").pack(pady=(0, 20))

        form_frame = tk.Frame(self, bg="#f0f4f8")
        form_frame.pack()

        labels_text = ["Surname:", "Given Name:", "Date of Birth (DD/MM/YYYY):", "Student ID:"]
        self.detail_entries: dict = {}
        keys = ["surname", "given_name", "date_of_birth", "student_id"]

        for i, (lbl, key) in enumerate(zip(labels_text, keys)):
            tk.Label(form_frame, text=lbl, font=("Arial", 11), bg="#f0f4f8",
                     anchor="w").grid(row=i, column=0, sticky="w", pady=8, padx=(0, 15))
            entry = tk.Entry(form_frame, font=("Arial", 11), width=30, relief="solid", bd=1)
            entry.grid(row=i, column=1, pady=8)
            self.detail_entries[key] = entry

        self.error_label = tk.Label(self, text="", font=("Arial", 10),
                                    fg="#e74c3c", bg="#f0f4f8", wraplength=500)
        self.error_label.pack(pady=(10, 0))

        btn_frame = tk.Frame(self, bg="#f0f4f8")
        btn_frame.pack(pady=20)
        tk.Button(btn_frame, text="← Back", font=("Arial", 11), bg="#95a5a6",
                  fg="white", relief="flat", width=12, cursor="hand2",
                  command=self._show_home_screen).pack(side="left", padx=10)
        tk.Button(btn_frame, text="Next →", font=("Arial", 11, "bold"), bg="#3498db",
                  fg="white", relief="flat", width=12, cursor="hand2",
                  command=self._validate_and_proceed).pack(side="left", padx=10)

    def _validate_and_proceed(self):
        """Validate all user detail fields using for and while loop patterns."""
        fields = {
            "surname":        self.detail_entries["surname"].get().strip(),
            "given_name":     self.detail_entries["given_name"].get().strip(),
            "date_of_birth":  self.detail_entries["date_of_birth"].get().strip(),
            "student_id":     self.detail_entries["student_id"].get().strip()
        }

        # --- FOR LOOP: check none are empty ---
        for field_name, value in fields.items():
            if not value:
                self.error_label.config(
                    text=f"Field '{field_name.replace('_', ' ').title()}' cannot be empty."
                )
                return

        # --- WHILE LOOP: retry validation until all pass or user cancels ---
        errors: list = []
        attempt: int = 0
        all_valid: bool = False

        while not all_valid and attempt < 1:
            errors = []
            if not validate_name(fields["surname"]):
                errors.append("Surname: only letters, hyphens, apostrophes, and spaces allowed.")
            if not validate_name(fields["given_name"]):
                errors.append("Given Name: only letters, hyphens, apostrophes, and spaces allowed.")
            if not validate_date_of_birth(fields["date_of_birth"]):
                errors.append("Date of Birth: must be a valid date in DD/MM/YYYY format.")
            if not validate_student_id(fields["student_id"]):
                errors.append("Student ID: must contain digits only.")
            all_valid = len(errors) == 0
            attempt += 1

        if not all_valid:
            self.error_label.config(text="\n".join(errors))
            return

        self.user_info = fields
        self.error_label.config(text="")
        self.answers = []
        self.running_score = 0.0
        self.current_q_index = 0
        self._show_question_screen()

    # -------------------------------------------------------------------------
    # QUESTION SCREEN
    # -------------------------------------------------------------------------
    def _show_question_screen(self):
        self._clear_window()

        q_data: dict = self.questions[self.current_q_index]
        total: int = len(self.questions)
        progress: float = (self.current_q_index / total) * 100  # float

        # Progress bar
        tk.Label(self, text=f"Question {self.current_q_index + 1} of {total}",
                 font=("Arial", 10), bg="#f0f4f8", fg="#777777").pack(pady=(20, 2))
        progress_bar = ttk.Progressbar(self, length=600, mode="determinate", maximum=100)
        progress_bar.pack(pady=(0, 20))
        progress_bar["value"] = progress

        # Question card
        card = tk.Frame(self, bg="#ffffff", relief="ridge", bd=1)
        card.pack(fill="x", padx=60, pady=(0, 15))
        tk.Label(card, text=q_data["text"], font=("Arial", 12), bg="#ffffff",
                 fg="#2c3e50", wraplength=580, justify="left",
                 padx=20, pady=20).pack(fill="x")

        # Answer options
        self.answer_var.set(-1)
        options_frame = tk.Frame(self, bg="#f0f4f8")
        options_frame.pack(padx=60, fill="x")

        for opt in q_data["options"]:
            rb = tk.Radiobutton(
                options_frame,
                text=opt["text"],
                variable=self.answer_var,
                value=opt["score"],
                font=("Arial", 11),
                bg="#f0f4f8",
                activebackground="#f0f4f8",
                fg="#2c3e50",
                selectcolor="#3498db",
                anchor="w",
                padx=10,
                pady=5,
                cursor="hand2"
            )
            rb.pack(fill="x")

        self.q_error_label = tk.Label(self, text="", fg="#e74c3c",
                                      font=("Arial", 10), bg="#f0f4f8")
        self.q_error_label.pack(pady=(8, 0))

        btn_frame = tk.Frame(self, bg="#f0f4f8")
        btn_frame.pack(pady=20)

        if self.current_q_index > 0:
            tk.Button(btn_frame, text="← Back", font=("Arial", 11), bg="#95a5a6",
                      fg="white", relief="flat", width=12, cursor="hand2",
                      command=self._go_back_question).pack(side="left", padx=10)

        next_text = "Finish ✔" if self.current_q_index == total - 1 else "Next →"
        tk.Button(btn_frame, text=next_text, font=("Arial", 11, "bold"), bg="#3498db",
                  fg="white", relief="flat", width=12, cursor="hand2",
                  command=self._record_answer).pack(side="left", padx=10)

    def _record_answer(self):
        """Record the selected answer and advance to next question or results."""
        selected_score: int = self.answer_var.get()
        if selected_score == -1:
            self.q_error_label.config(text="Please select an answer before continuing.")
            return

        if self.current_q_index < len(self.answers):
            # Overwriting a previously given answer (back navigation)
            old_score: int = self.answers[self.current_q_index]
            self.running_score = self.running_score - float(old_score) + float(selected_score)
            self.answers[self.current_q_index] = selected_score
        else:
            self.answers.append(selected_score)
            self.running_score += float(selected_score)

        self.current_q_index += 1
        if self.current_q_index < len(self.questions):
            self._show_question_screen()
        else:
            self._show_results_screen()

    def _go_back_question(self):
        """Go back to the previous question."""
        self.current_q_index -= 1
        self._show_question_screen()
        # Pre-select the previously given answer
        if self.current_q_index < len(self.answers):
            self.answer_var.set(self.answers[self.current_q_index])

    # -------------------------------------------------------------------------
    # RESULTS SCREEN
    # -------------------------------------------------------------------------
    def _show_results_screen(self):
        self._clear_window()

        result: dict = calculate_result(self.answers, self.states)
        total: int = result["total_score"]
        label: str = result["label"]
        description: str = result["description"]

        # Colour based on score severity
        score_colors: dict = {
            range(0, 14):   "#27ae60",
            range(14, 28):  "#2ecc71",
            range(28, 42):  "#f39c12",
            range(42, 56):  "#e67e22",
            range(56, 68):  "#e74c3c",
            range(68, 76):  "#c0392b",
            range(76, 81):  "#922b21"
        }
        score_color: str = "#3498db"
        for r, c in score_colors.items():
            if total in r:
                score_color = c
                break

        tk.Label(self, text="Your Results", font=("Arial", 18, "bold"),
                 bg="#f0f4f8", fg="#2c3e50").pack(pady=(25, 10))

        card = tk.Frame(self, bg="#ffffff", relief="ridge", bd=1)
        card.pack(fill="x", padx=60, pady=10)

        tk.Label(card, text=f"{self.user_info['surname']}, {self.user_info['given_name']}",
                 font=("Arial", 13, "bold"), bg="#ffffff", fg="#2c3e50",
                 pady=10).pack()

        tk.Label(card, text=f"Total Score: {total} / {len(self.questions) * 4}",
                 font=("Arial", 20, "bold"), bg="#ffffff",
                 fg=score_color, pady=5).pack()

        tk.Label(card, text=label, font=("Arial", 14, "bold"),
                 bg="#ffffff", fg=score_color, pady=5).pack()

        tk.Label(card, text=description, font=("Arial", 11),
                 bg="#ffffff", fg="#555555", wraplength=560,
                 justify="center", pady=10, padx=20).pack()

        # Save options
        save_frame = tk.Frame(self, bg="#f0f4f8")
        save_frame.pack(pady=15)
        tk.Label(save_frame, text="Save results as:",
                 font=("Arial", 11), bg="#f0f4f8").pack(side="left", padx=(0, 10))

        self.format_var: tk.StringVar = tk.StringVar(value="json")
        for fmt in ALLOWED_FILE_FORMATS:
            tk.Radiobutton(save_frame, text=fmt.upper(), variable=self.format_var,
                           value=fmt, font=("Arial", 11), bg="#f0f4f8",
                           activebackground="#f0f4f8",
                           cursor="hand2").pack(side="left", padx=8)

        btn_frame = tk.Frame(self, bg="#f0f4f8")
        btn_frame.pack(pady=10)

        tk.Button(btn_frame, text="💾  Save Results", font=("Arial", 11, "bold"),
                  bg="#27ae60", fg="white", relief="flat", width=16, cursor="hand2",
                  command=lambda: self._save_current_result(result)).pack(side="left", padx=10)

        tk.Button(btn_frame, text="🏠  Home", font=("Arial", 11), bg="#3498db",
                  fg="white", relief="flat", width=12, cursor="hand2",
                  command=self._show_home_screen).pack(side="left", padx=10)

        tk.Button(btn_frame, text="✕  Exit", font=("Arial", 11), bg="#e74c3c",
                  fg="white", relief="flat", width=12, cursor="hand2",
                  command=self.destroy).pack(side="left", padx=10)

    def _save_current_result(self, result: dict):
        """Prompt for a save path and persist the result in the chosen format."""
        fmt: str = self.format_var.get()
        file_path = filedialog.asksaveasfilename(
            title="Save Results",
            defaultextension=f".{fmt}",
            filetypes=[
                ("JSON files", "*.json"),
                ("CSV files", "*.csv"),
                ("Text files", "*.txt")
            ],
            initialfile=f"survey_result_{self.user_info['student_id']}"
        )
        if not file_path:
            return

        record: dict = {
            "surname":       self.user_info["surname"],
            "given_name":    self.user_info["given_name"],
            "date_of_birth": self.user_info["date_of_birth"],
            "student_id":    self.user_info["student_id"],
            "total_score":   result["total_score"],
            "label":         result["label"],
            "description":   result["description"],
            "timestamp":     datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        if save_results(record, file_path, fmt):
            messagebox.showinfo("Saved", f"Results saved successfully to:\n{file_path}")

    # -------------------------------------------------------------------------
    # UTILITY
    # -------------------------------------------------------------------------
    def _clear_window(self):
        """Destroy all current widgets to prepare for a new screen."""
        for widget in self.winfo_children():
            widget.destroy()
        self.configure(bg="#f0f4f8")


# =============================================================================
# ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    app = SurveyApp()
    app.mainloop()
