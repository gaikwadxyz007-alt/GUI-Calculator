import tkinter as tk
from tkinter import messagebox, filedialog
import math
import re

try:
    import speech_recognition as sr
    import pyttsx3
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False


class UltraModernCalculatorV2:
    def __init__(self, root):
        self.root = root
        self.root.title("Ultra Modern Scientific Calculator V2")
        self.root.geometry("1100x700")
        self.root.minsize(950, 620)
        self.root.configure(bg="#0f1115")

        self.expression = ""
        self.last_answer = "0"
        self.history = []
        self.angle_mode = "DEG"   # DEG / RAD

        self.colors = {
            "bg": "#0f1115",
            "panel": "#171b22",
            "entry_bg": "#0b0e13",
            "button": "#232a36",
            "operator": "#3a7afe",
            "special": "#7c4dff",
            "danger": "#ff5c5c",
            "text": "#f5f7fb",
            "muted": "#aab4c3",
            "history_bg": "#12161d",
            "accent": "#00c2a8",
        }

        if VOICE_AVAILABLE:
            try:
                self.engine = pyttsx3.init()
                self.engine.setProperty("rate", 165)
            except Exception:
                self.engine = None
        else:
            self.engine = None

        self.create_menu()
        self.create_ui()
        self.bind_keys()

    def create_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Save History", command=self.save_history)
        file_menu.add_command(label="Clear History", command=self.clear_history)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        menubar.add_cascade(label="File", menu=file_menu)

        edit_menu = tk.Menu(menubar, tearoff=0)
        edit_menu.add_command(label="Clear", command=self.clear)
        edit_menu.add_command(label="Backspace", command=self.backspace)
        edit_menu.add_command(label="Copy Result", command=self.copy_result)
        menubar.add_cascade(label="Edit", menu=edit_menu)

        mode_menu = tk.Menu(menubar, tearoff=0)
        mode_menu.add_command(label="Toggle DEG/RAD", command=self.toggle_mode)
        menubar.add_cascade(label="Mode", menu=mode_menu)

        voice_menu = tk.Menu(menubar, tearoff=0)
        voice_menu.add_command(label="Start Voice Input", command=self.voice_input)
        voice_menu.add_command(label="Speak Last Result", command=lambda: self.speak(self.last_answer))
        menubar.add_cascade(label="Voice", menu=voice_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="Voice Commands Help", command=self.show_voice_help)
        help_menu.add_command(label="About", command=self.show_about)
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)

    def create_ui(self):
        top_frame = tk.Frame(self.root, bg=self.colors["bg"])
        top_frame.pack(fill="x", padx=16, pady=(14, 8))

        title = tk.Label(
            top_frame,
            text="Ultra Modern Scientific Calculator V2",
            font=("Segoe UI", 22, "bold"),
            bg=self.colors["bg"],
            fg=self.colors["text"]
        )
        title.pack(anchor="w")

        subtitle = tk.Label(
            top_frame,
            text="Scientific • DEG/RAD • Voice • History • Keyboard Support",
            font=("Segoe UI", 10),
            bg=self.colors["bg"],
            fg=self.colors["muted"]
        )
        subtitle.pack(anchor="w", pady=(2, 0))

        main_frame = tk.Frame(self.root, bg=self.colors["bg"])
        main_frame.pack(fill="both", expand=True, padx=16, pady=(4, 16))

        left_panel = tk.Frame(main_frame, bg=self.colors["panel"])
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 10))

        right_panel = tk.Frame(main_frame, bg=self.colors["history_bg"], width=320)
        right_panel.pack(side="right", fill="y")
        right_panel.pack_propagate(False)

        display_wrap = tk.Frame(left_panel, bg=self.colors["panel"])
        display_wrap.pack(fill="x", padx=16, pady=16)

        self.small_label = tk.Label(
            display_wrap,
            text="Ready",
            font=("Consolas", 12),
            anchor="e",
            bg=self.colors["panel"],
            fg=self.colors["muted"]
        )
        self.small_label.pack(fill="x", pady=(0, 6))

        self.mode_label = tk.Label(
            display_wrap,
            text=f"Mode: {self.angle_mode}",
            font=("Segoe UI", 11, "bold"),
            anchor="e",
            bg=self.colors["panel"],
            fg=self.colors["accent"]
        )
        self.mode_label.pack(fill="x", pady=(0, 8))

        self.entry = tk.Entry(
            display_wrap,
            font=("Consolas", 28, "bold"),
            bg=self.colors["entry_bg"],
            fg=self.colors["text"],
            insertbackground=self.colors["text"],
            relief="flat",
            justify="right",
            bd=0
        )
        self.entry.pack(fill="x", ipady=18)

        quick_frame = tk.Frame(left_panel, bg=self.colors["panel"])
        quick_frame.pack(fill="x", padx=16, pady=(0, 10))

        self.make_top_button(quick_frame, "Voice", self.voice_input, self.colors["special"], 0, 0)
        self.make_top_button(quick_frame, "Save History", self.save_history, self.colors["accent"], 0, 1)
        self.make_top_button(quick_frame, "Copy Result", self.copy_result, self.colors["operator"], 0, 2)
        self.make_top_button(quick_frame, "Clear", self.clear, self.colors["danger"], 0, 3)

        button_frame = tk.Frame(left_panel, bg=self.colors["panel"])
        button_frame.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        buttons = [
            ["(", ")", "Ans", "Mode", "C"],
            ["sin", "cos", "tan", "sqrt", "Back"],
            ["log", "ln", "π", "e", "^"],
            ["7", "8", "9", "/", "x²"],
            ["4", "5", "6", "*", "x³"],
            ["1", "2", "3", "-", "fact"],
            ["0", ".", "+/-", "+", "="]
        ]

        for r, row in enumerate(buttons):
            for c, text in enumerate(row):
                self.make_calc_button(button_frame, text, r, c)

        for i in range(7):
            button_frame.grid_rowconfigure(i, weight=1)
        for i in range(5):
            button_frame.grid_columnconfigure(i, weight=1)

        history_title = tk.Label(
            right_panel,
            text="History",
            font=("Segoe UI", 18, "bold"),
            bg=self.colors["history_bg"],
            fg=self.colors["text"]
        )
        history_title.pack(anchor="w", padx=16, pady=(16, 8))

        self.history_listbox = tk.Listbox(
            right_panel,
            font=("Consolas", 12),
            bg="#0d1117",
            fg=self.colors["text"],
            selectbackground=self.colors["operator"],
            selectforeground="white",
            relief="flat",
            bd=0,
            highlightthickness=0
        )
        self.history_listbox.pack(fill="both", expand=True, padx=16, pady=(0, 12))
        self.history_listbox.bind("<Double-Button-1>", self.use_history_item)

        history_btns = tk.Frame(right_panel, bg=self.colors["history_bg"])
        history_btns.pack(fill="x", padx=16, pady=(0, 16))

        self.make_history_button(history_btns, "Use Selected", self.use_selected_history, 0, 0)
        self.make_history_button(history_btns, "Save", self.save_history, 0, 1)
        self.make_history_button(history_btns, "Clear", self.clear_history, 1, 0, colspan=2)

    def rounded_style(self, widget, bg, fg="white"):
        widget.configure(
            bg=bg,
            fg=fg,
            relief="flat",
            bd=0,
            activeforeground=fg,
            cursor="hand2",
            font=("Segoe UI", 12, "bold"),
            padx=10,
            pady=10
        )

    def make_top_button(self, parent, text, command, color, row, col):
        btn = tk.Button(parent, text=text, command=command)
        self.rounded_style(btn, color)
        btn.grid(row=row, column=col, padx=6, pady=6, sticky="nsew", ipadx=8, ipady=6)
        parent.grid_columnconfigure(col, weight=1)

    def make_history_button(self, parent, text, command, row, col, colspan=1):
        btn = tk.Button(parent, text=text, command=command)
        self.rounded_style(btn, self.colors["button"])
        btn.grid(row=row, column=col, columnspan=colspan, padx=6, pady=6, sticky="nsew")
        for i in range(2):
            parent.grid_columnconfigure(i, weight=1)

    def make_calc_button(self, parent, text, row, col):
        if text == "=":
            bg = self.colors["operator"]
        elif text in ["C", "Back"]:
            bg = self.colors["danger"]
        elif text in ["sin", "cos", "tan", "sqrt", "log", "ln", "π", "e", "^", "x²", "x³", "fact", "Ans", "Mode"]:
            bg = self.colors["special"]
        else:
            bg = self.colors["button"]

        btn = tk.Button(parent, text=text, command=lambda t=text: self.on_button_click(t))
        self.rounded_style(btn, bg)
        btn.configure(font=("Segoe UI", 14, "bold"))
        btn.grid(row=row, column=col, padx=7, pady=7, sticky="nsew", ipadx=8, ipady=10)

    def bind_keys(self):
        self.root.bind("<Key>", self.key_handler)
        self.root.bind("<Return>", lambda event: self.calculate())
        self.root.bind("<KP_Enter>", lambda event: self.calculate())
        self.root.bind("<BackSpace>", lambda event: self.backspace())
        self.root.bind("<Escape>", lambda event: self.clear())

    def key_handler(self, event):
        key = event.char
        allowed = "0123456789+-*/().%"

        if key in allowed:
            self.expression += key
            self.update_entry()
        elif event.keysym == "Return":
            self.calculate()
        elif event.keysym == "BackSpace":
            self.backspace()

    def on_button_click(self, text):
        if text == "C":
            self.clear()
        elif text == "Back":
            self.backspace()
        elif text == "=":
            self.calculate()
        elif text == "Ans":
            self.expression += self.last_answer
            self.update_entry()
        elif text == "Mode":
            self.toggle_mode()
        elif text == "π":
            self.expression += str(math.pi)
            self.update_entry()
        elif text == "e":
            self.expression += str(math.e)
            self.update_entry()
        elif text == "sin":
            self.expression += "sin("
            self.update_entry()
        elif text == "cos":
            self.expression += "cos("
            self.update_entry()
        elif text == "tan":
            self.expression += "tan("
            self.update_entry()
        elif text == "sqrt":
            self.expression += "sqrt("
            self.update_entry()
        elif text == "log":
            self.expression += "log10("
            self.update_entry()
        elif text == "ln":
            self.expression += "log("
            self.update_entry()
        elif text == "x²":
            self.expression += "**2"
            self.update_entry()
        elif text == "x³":
            self.expression += "**3"
            self.update_entry()
        elif text == "^":
            self.expression += "**"
            self.update_entry()
        elif text == "fact":
            self.expression += "factorial("
            self.update_entry()
        elif text == "+/-":
            self.toggle_sign()
        else:
            self.expression += text
            self.update_entry()

    def update_entry(self):
        self.entry.delete(0, tk.END)
        self.entry.insert(0, self.expression)

    def clear(self):
        self.expression = ""
        self.small_label.config(text="Cleared")
        self.update_entry()

    def backspace(self):
        self.expression = self.expression[:-1]
        self.small_label.config(text="Backspace")
        self.update_entry()

    def toggle_sign(self):
        if self.expression:
            if self.expression.startswith("-"):
                self.expression = self.expression[1:]
            else:
                self.expression = "-" + self.expression
            self.update_entry()

    def toggle_mode(self):
        if self.angle_mode == "DEG":
            self.angle_mode = "RAD"
        else:
            self.angle_mode = "DEG"

        self.mode_label.config(text=f"Mode: {self.angle_mode}")
        self.small_label.config(text=f"Angle mode changed to {self.angle_mode}")

    def safe_eval(self, expr):
        def sin_func(x):
            return math.sin(math.radians(x)) if self.angle_mode == "DEG" else math.sin(x)

        def cos_func(x):
            return math.cos(math.radians(x)) if self.angle_mode == "DEG" else math.cos(x)

        def tan_func(x):
            return math.tan(math.radians(x)) if self.angle_mode == "DEG" else math.tan(x)

        allowed_names = {
            "sin": sin_func,
            "cos": cos_func,
            "tan": tan_func,
            "sqrt": math.sqrt,
            "log10": math.log10,
            "log": math.log,
            "factorial": math.factorial,
            "pi": math.pi,
            "e": math.e,
            "abs": abs,
            "pow": pow,
        }

        expr = expr.replace("^", "**")
        return eval(expr, {"__builtins__": {}}, allowed_names)

    def calculate(self):
        if not self.expression.strip():
            return

        try:
            result = self.safe_eval(self.expression)
            history_item = f"{self.expression} = {result}"
            self.history.append(history_item)
            self.history_listbox.insert(tk.END, history_item)
            self.last_answer = str(result)
            self.small_label.config(text=history_item)
            self.expression = str(result)
            self.update_entry()
            self.speak(f"Result is {result}")
        except Exception:
            messagebox.showerror("Error", "Invalid expression")
            self.small_label.config(text="Error")
            self.expression = ""
            self.update_entry()

    def use_history_item(self, event=None):
        self.use_selected_history()

    def use_selected_history(self):
        selection = self.history_listbox.curselection()
        if not selection:
            return
        item = self.history_listbox.get(selection[0])
        if "=" in item:
            result = item.split("=")[-1].strip()
            self.expression += result
            self.update_entry()

    def clear_history(self):
        self.history.clear()
        self.history_listbox.delete(0, tk.END)
        self.small_label.config(text="History cleared")

    def save_history(self):
        if not self.history:
            messagebox.showinfo("Info", "History is empty")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")]
        )

        if not file_path:
            return

        try:
            with open(file_path, "w", encoding="utf-8") as file:
                file.write("Ultra Modern Scientific Calculator V2 - History\n")
                file.write("=" * 55 + "\n\n")
                for item in self.history:
                    file.write(item + "\n")
            messagebox.showinfo("Saved", "History saved successfully")
            self.small_label.config(text="Saved to file")
        except Exception as e:
            messagebox.showerror("Error", f"Could not save file:\n{e}")

    def copy_result(self):
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.last_answer)
            self.root.update()
            self.small_label.config(text="Result copied")
        except Exception:
            messagebox.showerror("Error", "Could not copy result")

    def speak(self, text):
        if self.engine:
            try:
                self.engine.say(str(text))
                self.engine.runAndWait()
            except Exception:
                pass

    def normalize_voice_expression(self, text):
        text = text.lower().strip()

        text = text.replace("open bracket", "(")
        text = text.replace("close bracket", ")")
        text = text.replace("to the power of", "**")
        text = text.replace("multiplied by", "*")
        text = text.replace("times", "*")
        text = text.replace("divided by", "/")
        text = text.replace("plus", "+")
        text = text.replace("minus", "-")
        text = text.replace("point", ".")
        text = text.replace("square root of", "sqrt(")
        text = text.replace("sine of", "sin(")
        text = text.replace("cosine of", "cos(")
        text = text.replace("tangent of", "tan(")
        text = text.replace("factorial of", "factorial(")
        text = text.replace("log base ten of", "log10(")
        text = text.replace("natural log of", "log(")
        text = text.replace("answer", self.last_answer)
        text = text.replace("ans", self.last_answer)

        expr = text.replace(" ", "")

        funcs = ["sqrt(", "sin(", "cos(", "tan(", "factorial(", "log10(", "log("]
        for func in funcs:
            count = expr.count(func)
            if count > 0:
                expr += ")" * count

        expr = re.sub(r"[^0-9a-zA-Z\+\-\*/%\.\(\)]", "", expr)
        return expr

    def voice_input(self):
        if not VOICE_AVAILABLE:
            messagebox.showwarning(
                "Voice Not Available",
                "Install SpeechRecognition, pyttsx3, and pyaudio first."
            )
            return

        recognizer = sr.Recognizer()

        try:
            with sr.Microphone() as source:
                self.small_label.config(text="Listening...")
                self.root.update()
                recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = recognizer.listen(source, timeout=6, phrase_time_limit=8)

            spoken_text = recognizer.recognize_google(audio)
            expression = self.normalize_voice_expression(spoken_text)

            self.small_label.config(text=f"Voice: {spoken_text}")
            self.expression = expression
            self.update_entry()
        except sr.UnknownValueError:
            messagebox.showerror("Voice Error", "Could not understand your voice")
            self.small_label.config(text="Voice not understood")
        except sr.RequestError:
            messagebox.showerror("Voice Error", "Internet is required for voice recognition")
            self.small_label.config(text="Voice service unavailable")
        except Exception as e:
            messagebox.showerror("Voice Error", f"Voice input failed:\n{e}")
            self.small_label.config(text="Voice failed")

    def show_voice_help(self):
        help_text = (
            "Example voice commands:\n\n"
            "5 plus 7\n"
            "9 multiplied by 8\n"
            "100 divided by 4\n"
            "square root of 81\n"
            "sine of 30\n"
            "cosine of 60\n"
            "tangent of 45\n"
            "factorial of 5\n"
            "open bracket 5 plus 3 close bracket multiplied by 2\n"
        )
        messagebox.showinfo("Voice Commands Help", help_text)

    def show_about(self):
        messagebox.showinfo(
            "About",
            "Ultra Modern Scientific Calculator V2\n\n"
            "Features:\n"
            "- Scientific functions\n"
            "- DEG/RAD mode\n"
            "- Voice input\n"
            "- History panel\n"
            "- Save history\n"
            "- Keyboard support"
        )


if __name__ == "__main__":
    root = tk.Tk()
    app = UltraModernCalculatorV2(root)
    root.mainloop()