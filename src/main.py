from read_write_main import main_read_write
from train_nn import load_and_classify_all
from llama_int import summarize_results

from pprint import pprint
import pickle, sys

import customtkinter as ctk
import tkinter as tk
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import random



# Set appearance mode to Dark and use a dark color theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")  # Customize the theme if needed

class BrainTestApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Brain Electrical Testing System")
        self.configure(bg="#1e1e2f")  # Dark background

        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()

        self.geometry(f"{screen_width}x{screen_height}")
        
        self.attributes('-fullscreen', True)

        # Main container fills the entire window
        self.main_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#2c2c3c")
        self.main_frame.pack(fill="both", expand=True)

        # Header frame with title and control buttons (with internal padding)
        self.header_frame = ctk.CTkFrame(self.main_frame, corner_radius=15, fg_color="#2c2c3c")
        self.header_frame.pack(fill="x", pady=(20, 10), padx=20)

        self.title_label = ctk.CTkLabel(
            self.header_frame,
            text="Brain Electrical Testing System",
            font=("Helvetica", 28, "bold"),
            text_color="#ffffff"
        )
        self.title_label.pack(side="left", padx=10)

        self.run_button = ctk.CTkButton(
            self.header_frame,
            text="Run Test",
            command=self.run_test,
            fg_color="#4c4c6d",
            hover_color="#5c5c7d"
        )
        self.run_button.pack(side="left", padx=10)

        self.exit_button = ctk.CTkButton(
            self.header_frame,
            text="Exit Fullscreen",
            command=self.exit_fullscreen,
            fg_color="#4c4c6d",
            hover_color="#5c5c7d"
        )
        self.exit_button.pack(side="left", padx=10)

        # Graph frame to hold the matplotlib plot
        self.graph_frame = ctk.CTkFrame(self.main_frame, corner_radius=15, fg_color="#2c2c3c")
        self.graph_frame.pack(fill="both", expand=True, pady=(10, 20), padx=20)
        self.canvas = None

        # Results frame for test summary and diagnosis
        self.results_frame = ctk.CTkFrame(self.main_frame, corner_radius=15, fg_color="#2c2c3c")
        self.results_frame.pack(fill="both", expand=True, pady=(0, 20), padx=20)

        # Test Summary Panel with refined font style
        self.summary_frame = ctk.CTkFrame(self.results_frame, corner_radius=15, fg_color="#3c3c4c")
        self.summary_frame.grid(row=0, column=0, padx=(0, 10), sticky="nsew")
        self.summary_label = ctk.CTkLabel(
            self.summary_frame,
            text="Test Summary:",
            font=("Helvetica", 20, "bold"),
            text_color="#ffffff"
        )
        self.summary_label.pack(anchor="w", pady=(10, 5), padx=10)
        self.summary_text = ctk.CTkTextbox(
            self.summary_frame,
            height=150,
            wrap="word",
            fg_color="#3c3c4c",
            text_color="#ffffff"
        )
        self.summary_text.pack(fill="both", expand=True, padx=10, pady=10)

        # Diagnosis Panel with refined font style
        self.diagnosis_frame = ctk.CTkFrame(self.results_frame, corner_radius=15, fg_color="#3c3c4c")
        self.diagnosis_frame.grid(row=0, column=1, padx=(10, 0), sticky="nsew")
        self.diagnosis_label = ctk.CTkLabel(
            self.diagnosis_frame,
            text="Diagnosis:",
            font=("Helvetica", 20, "bold"),
            text_color="#ffffff"
        )
        self.diagnosis_label.pack(anchor="w", pady=(10, 5), padx=10)
        self.diagnosis_text = ctk.CTkTextbox(
            self.diagnosis_frame,
            height=150,
            wrap="word",
            fg_color="#3c3c4c",
            text_color="#ffffff"
        )
        self.diagnosis_text.pack(fill="both", expand=True, padx=10, pady=10)

        # Configure grid weights for responsiveness
        self.results_frame.grid_columnconfigure(0, weight=1)
        self.results_frame.grid_columnconfigure(1, weight=1)

        # Bind Escape key to exit full-screen mode
        self.bind("<Escape>", lambda e: self.exit_fullscreen())

    def run_test(self):
        fig, summary_message, diagnosis_message = run_test_return_data()

        # Clear any existing canvas before drawing a new one
        if self.canvas:
            self.canvas.get_tk_widget().destroy()

        # Embed the matplotlib figure into the customtkinter graph frame
        self.canvas = FigureCanvasTkAgg(fig, master=self.graph_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # Update the test summary area with a descriptive paragraph
        self.summary_text.delete("1.0", tk.END)
        self.summary_text.insert(tk.END, summary_message)

        # Update the diagnosis area with a concise diagnostic message
        self.diagnosis_text.delete("1.0", tk.END)
        self.diagnosis_text.insert(tk.END, diagnosis_message)

    def exit_fullscreen(self):
        self.attributes('-fullscreen', False)


def repeat_to_fill(lst, l):
    new_lst = []
    for i in lst: new_lst.append(i)
    for i in range(l-len(lst)):
        new_lst.append(lst[i % len(lst)])
    return new_lst


def run_test_return_data():
    zipped_data = main_read_write()

    zipped_data = repeat_to_fill([zipped_data[__] for __ in [int(_) for _ in sys.argv[sys.argv.index("--electrodes")+1].split(",")]], 21)

    pred = load_and_classify_all("./trained", zipped_data)

    text = summarize_results(pred)

    result_suite = {
        "zipped_data": zipped_data,
        "prediction": pred,
        "llm_summary": text
    }

    with open("./full_suite_result.obj", "wb") as file:
        pickle.dump(result_suite, file)

    x, y = range(10), range(10)

    fig = Figure(figsize=(6, 4), dpi=100, facecolor="#2c2c3c")
    ax = fig.add_subplot(111)
    ax.plot(x, y, marker='o', linestyle='-', linewidth=2, color="#4caf50")
    ax.set_title("Electrical Signal Graph", fontsize=14, color="#ffffff")
    ax.set_xlabel("Time (s)", color="#ffffff")
    ax.set_ylabel("Signal Intensity", color="#ffffff")
    ax.tick_params(axis='x', colors="#ffffff")
    ax.tick_params(axis='y', colors="#ffffff")
    ax.grid(True, linestyle='--', alpha=0.7, color="#555555")

    return fig, text, pred

if __name__ == "__main__":

    app = BrainTestApp()
    app.mainloop()


    