import tkinter as tk
from tkinter import messagebox
import math

# Voice libraries
try:
    import speech_recognition as sr
    import pyttsx3
    VOICE_AVAILABLE = True
except ImportError:
    VOICE_AVAILABLE = False


class ScientificCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Scientific Calculator")
        self.root.geometry("900x600")
        self.root.configure(bg="#1e1e1e")

        self.expression = ""
        self.history = []

        # Voice engine
        if VOICE_AVAILABLE:
            self.engine = pyttsx3.init()
        else:
            self.engine = None

        self.create_ui()
        self.bind_keys()

    def create_ui(self):
        # Main display frame
        display_frame = tk.Frame(self.root, bg="#1e1e1e")
        display_frame.pack(fill="x", padx=10, pady=10)

        self.entry = tk.Entry(
            display_frame,
            font=("Consolas", 24),
            bd=8,
            relief="flat",
            bg="#2d2d2d",
            fg="white",
            insertbackground="white",
            justify="right"
        )
        self.entry.pack(fill="x", ipady=10)

        # Main content frame
        content_frame = tk.Frame(self.root, bg="#1e1e1e")
        content_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # Calculator buttons frame
        calc_frame = tk.Frame(content_frame, bg="#1e1e1e")
        calc_frame.pack(side="left", fill="both", expand=True)

        # History frame
        history_frame = tk.Frame(content_frame, bg="#252526", width=250)
        history_frame.pack(side="right", fill="y", padx=(10, 0))

        history_label = tk.Label(
            history_frame,
            text="History",
            font=("Arial", 16, "bold"),
            bg="#252526",
            fg="white"
        )
        history_label.pack(pady=10)

        self.history_listbox = tk.Listbox(
            history_frame,
            font=("Consolas", 12),
            bg="#1e1e1e",
            fg="white",
            selectbackground="#007acc",
            width=30,
            height=25
        )
        self.history_listbox.pack(fill="both", expand=True, padx=10, pady=10)

        clear_history_btn = tk.Button(
            history_frame,
            text="Clear History",
            font=("Arial", 12, "bold"),
            bg="#c586c0",
            fg="white",
            relief="flat",
            command=self.clear_history
        )
        clear_history_btn.pack(fill="x", padx=10, pady=10)

        buttons = [
            ["C", "(", ")", "/","sqrt"],
            ["7", "8", "9", "*","%"],
            ["4", "5", "6", "-","x²"],
            ["1", "2", "3", "+","x³"],
            ["0", ".", "=", "sin","cos"],
            ["tan", "log", "ln", "π","e"],
            ["Voice", "Back", "^", "fact","Ans"]
        ]

        for r, row in enumerate(buttons):
            for c, btn_text in enumerate(row):
                btn = tk.Button(
                    calc_frame,
                    text=btn_text,
                    font=("Arial", 14, "bold"),
                    bg="#3c3c3c",
                    fg="white",
                    activebackground="#007acc",
                    activeforeground="white",
                    relief="flat",
                    width=8,
                    height=2,
                    command=lambda text=btn_text: self.on_button_click(text)
                )
                btn.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")

        for i in range(7):
            calc_frame.grid_rowconfigure(i, weight=1)
        for i in range(5):
            calc_frame.grid_columnconfigure(i, weight=1)

    def bind_keys(self):
        self.root.bind("<Key>", self.key_input)
        self.root.bind("<Return>", lambda event: self.calculate())
        self.root.bind("<BackSpace>", lambda event: self.backspace())
        self.root.bind("<Escape>", lambda event: self.clear())

    def key_input(self, event):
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
        elif text == "=":
            self.calculate()
        elif text == "Back":
            self.backspace()
        elif text == "Voice":
            self.voice_input()
        elif text == "sqrt":
            self.expression += "math.sqrt("
            self.update_entry()
        elif text == "sin":
            self.expression += "math.sin("
            self.update_entry()
        elif text == "cos":
            self.expression += "math.cos("
            self.update_entry()
        elif text == "tan":
            self.expression += "math.tan("
            self.update_entry()
        elif text == "log":
            self.expression += "math.log10("
            self.update_entry()
        elif text == "ln":
            self.expression += "math.log("
            self.update_entry()
        elif text == "π":
            self.expression += str(math.pi)
            self.update_entry()
        elif text == "e":
            self.expression += str(math.e)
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
            self.expression += "math.factorial("
            self.update_entry()
        elif text == "Ans":
            if self.history:
                last_result = self.history[-1].split("=")[-1].strip()
                self.expression += last_result
                self.update_entry()
        else:
            self.expression += text
            self.update_entry()

    def update_entry(self):
        self.entry.delete(0, tk.END)
        self.entry.insert(tk.END, self.expression)

    def clear(self):
        self.expression = ""
        self.update_entry()

    def backspace(self):
        self.expression = self.expression[:-1]
        self.update_entry()

    def calculate(self):
        try:
            result = eval(self.expression)
            history_item = f"{self.expression} = {result}"
            self.history.append(history_item)
            self.history_listbox.insert(tk.END, history_item)

            self.expression = str(result)
            self.update_entry()
            self.speak_result(result)
        except Exception:
            messagebox.showerror("Error", "Invalid Expression")
            self.expression = ""
            self.update_entry()

    def clear_history(self):
        self.history.clear()
        self.history_listbox.delete(0, tk.END)

    def speak_result(self, result):
        if self.engine:
            try:
                self.engine.say(f"The result is {result}")
                self.engine.runAndWait()
            except Exception:
                pass

    def voice_input(self):
        if not VOICE_AVAILABLE:
            messagebox.showwarning(
                "Voice Feature Not Available",
                "Install speech_recognition, pyttsx3, and pyaudio first."
            )
            return

        recognizer = sr.Recognizer()

        try:
            with sr.Microphone() as source:
                messagebox.showinfo("Voice Input", "Speak your calculation now")
                audio = recognizer.listen(source, timeout=5)

            spoken_text = recognizer.recognize_google(audio).lower()

            spoken_text = spoken_text.replace("plus", "+")
            spoken_text = spoken_text.replace("minus", "-")
            spoken_text = spoken_text.replace("into", "*")
            spoken_text = spoken_text.replace("multiply by", "*")
            spoken_text = spoken_text.replace("multiplied by", "*")
            spoken_text = spoken_text.replace("divide by", "/")
            spoken_text = spoken_text.replace("divided by", "/")
            spoken_text = spoken_text.replace("power", "**")
            spoken_text = spoken_text.replace("x", "*")

            self.expression = spoken_text
            self.update_entry()

        except sr.UnknownValueError:
            messagebox.showerror("Error", "Could not understand voice")
        except sr.RequestError:
            messagebox.showerror("Error", "Internet required for voice recognition")
        except Exception as e:
            messagebox.showerror("Error", f"Voice input failed: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = ScientificCalculator(root)
    root.mainloop()