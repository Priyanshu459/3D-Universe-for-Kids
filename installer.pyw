import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import threading
import sys
import os

class SetupWizard(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("3D NASA Universe Explorer - Setup Wizard")
        self.geometry("600x400")
        self.resizable(False, False)
        self.configure(bg="#1E1E1E")
        
        # Style configuration
        self.style = ttk.Style(self)
        self.style.theme_use('clam')
        self.style.configure("TFrame", background="#1E1E1E")
        self.style.configure("TLabel", background="#1E1E1E", foreground="#FFFFFF", font=("Segoe UI", 12))
        self.style.configure("Header.TLabel", font=("Segoe UI", 20, "bold"), foreground="#00E5FF")
        self.style.configure("SubHeader.TLabel", font=("Segoe UI", 14), foreground="#A9A9A9")
        self.style.configure("Action.TButton", font=("Segoe UI", 11, "bold"), background="#007ACC", foreground="#FFFFFF", padding=6)
        self.style.map("Action.TButton", background=[("active", "#0098FF")])
        self.style.configure("Secondary.TButton", font=("Segoe UI", 11), background="#444444", foreground="#FFFFFF", padding=6)
        self.style.map("Secondary.TButton", background=[("active", "#666666")])
        self.style.configure("TProgressbar", thickness=20, background="#00E5FF", troughcolor="#333333")

        self.frames = {}
        self.current_frame = None
        self.install_thread = None
        self.install_success = False

        self._build_welcome_page()
        self._build_confirm_page()
        self._build_install_page()
        self._build_finish_page()

        self.show_frame("welcome")

    def show_frame(self, frame_name):
        if self.current_frame:
            self.current_frame.pack_forget()
        self.current_frame = self.frames[frame_name]
        self.current_frame.pack(fill="both", expand=True)

    def _build_welcome_page(self):
        f = ttk.Frame(self)
        self.frames["welcome"] = f
        
        content = ttk.Frame(f)
        content.pack(expand=True, fill="both", padx=40, pady=40)
        
        ttk.Label(content, text="Welcome to the NASA 3D Engine Setup", style="Header.TLabel").pack(anchor="w", pady=(0, 10))
        ttk.Label(content, text="The NASA Galactic Explorer Engine requires specific software\ndependencies to mathematically render 3D space.\n\nThis Setup Wizard will automatically configure your machine.", style="TLabel").pack(anchor="w", pady=10)
        
        btn_frame = ttk.Frame(f)
        btn_frame.pack(side="bottom", fill="x", padx=20, pady=20)
        ttk.Button(btn_frame, text="Next >", style="Action.TButton", command=lambda: self.show_frame("confirm")).pack(side="right")
        ttk.Button(btn_frame, text="Cancel", style="Secondary.TButton", command=self.destroy).pack(side="right", padx=10)

    def _build_confirm_page(self):
        f = ttk.Frame(self)
        self.frames["confirm"] = f
        
        content = ttk.Frame(f)
        content.pack(expand=True, fill="both", padx=40, pady=40)
        
        ttk.Label(content, text="Ready to Install", style="Header.TLabel").pack(anchor="w", pady=(0, 10))
        ttk.Label(content, text="The following dependencies will be securely downloaded:\n\n• ursina (3D Rendering Engine)\n• Pillow (Texture Processing)\n• deep-translator (AI Translations)\n• gTTS (Google Text-to-Speech Engine)\n• pyttsx3 (Native Audio Fallback)", style="TLabel", foreground="#88CCFF").pack(anchor="w", pady=10)
        
        btn_frame = ttk.Frame(f)
        btn_frame.pack(side="bottom", fill="x", padx=20, pady=20)
        ttk.Button(btn_frame, text="Install", style="Action.TButton", command=self.start_installation).pack(side="right")
        ttk.Button(btn_frame, text="< Back", style="Secondary.TButton", command=lambda: self.show_frame("welcome")).pack(side="right", padx=10)

    def _build_install_page(self):
        f = ttk.Frame(self)
        self.frames["install"] = f
        
        content = ttk.Frame(f)
        content.pack(expand=True, fill="both", padx=40, pady=80)
        
        ttk.Label(content, text="Installing Dependencies...", style="Header.TLabel").pack(anchor="center", pady=(0, 20))
        
        self.status_label = ttk.Label(content, text="Establishing secure connection to Python Package Index...", style="SubHeader.TLabel")
        self.status_label.pack(anchor="center", pady=10)
        
        self.progress = ttk.Progressbar(content, orient="horizontal", length=400, mode="indeterminate", style="TProgressbar")
        self.progress.pack(anchor="center", pady=20)

    def _build_finish_page(self):
        f = ttk.Frame(self)
        self.frames["finish"] = f
        
        content = ttk.Frame(f)
        content.pack(expand=True, fill="both", padx=40, pady=40)
        
        self.finish_title = ttk.Label(content, text="Installation Complete!", style="Header.TLabel")
        self.finish_title.pack(anchor="w", pady=(0, 10))
        self.finish_text = ttk.Label(content, text="The NASA Galactic Engine has been fully installed and is\nready to engage Hyperspace Warp limits on this PC.\n\nClick Launch to begin exploration.", style="TLabel")
        self.finish_text.pack(anchor="w", pady=10)
        
        btn_frame = ttk.Frame(f)
        btn_frame.pack(side="bottom", fill="x", padx=20, pady=20)
        self.launch_btn = ttk.Button(btn_frame, text="LAUNCH EXPLORER", style="Action.TButton", command=self.launch_app)
        self.launch_btn.pack(side="right")
        ttk.Button(btn_frame, text="Close", style="Secondary.TButton", command=self.destroy).pack(side="right", padx=10)

    def start_installation(self):
        self.show_frame("install")
        self.progress.start(10)
        self.install_thread = threading.Thread(target=self._run_pip_install, daemon=True)
        self.install_thread.start()
        self.after(200, self.check_install_status)

    def _run_pip_install(self):
        try:
            packages = ["ursina", "pillow", "pyttsx3", "deep-translator", "gTTS"]
            subprocess.check_call(
                [sys.executable, "-m", "pip", "install"] + packages,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            self.install_success = True
        except subprocess.CalledProcessError as e:
            self.install_success = False

    def check_install_status(self):
        if self.install_thread.is_alive():
            self.after(200, self.check_install_status)
        else:
            self.progress.stop()
            if self.install_success:
                self.show_frame("finish")
            else:
                self.show_frame("finish")
                self.finish_title.config(text="Installation Failed", foreground="#FF4444")
                self.finish_text.config(text="The terminal encountered a network error while downloading dependencies.\nPlease check your exact internet connection and run this Setup Wizard again.")
                self.launch_btn.pack_forget()

    def launch_app(self):
        try:
            app_script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "main.py")
            pythonw_exe = sys.executable.replace("python.exe", "pythonw.exe")
            subprocess.Popen([pythonw_exe, app_script], creationflags=subprocess.CREATE_NO_WINDOW)
        except Exception:
            subprocess.Popen([sys.executable.replace("python.exe", "pythonw.exe"), "main.py"], creationflags=subprocess.CREATE_NO_WINDOW)
        self.destroy()

if __name__ == "__main__":
    app = SetupWizard()
    app.mainloop()
