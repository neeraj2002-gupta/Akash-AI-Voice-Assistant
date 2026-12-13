import customtkinter as ctk
import tkinter as tk
import threading
import datetime
import main as akash

# ============================================================
# AKASH AI | CYBER INTELLIGENCE COMMAND CENTER
# Frontend only: existing main.py backend remains in use.
# ============================================================

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

BG = "#050914"
SIDEBAR = "#080F1D"
PANEL = "#0B1424"
PANEL_2 = "#0E1B2E"
BORDER = "#1A2B43"
CYAN = "#00E5FF"
GREEN = "#00F5A0"
BLUE = "#247BFF"
AMBER = "#FFC857"
PINK = "#FF4D8D"
WHITE = "#EAF4FF"
MUTED = "#7890AC"


class AkashAIApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("AKASH AI | Cyber Intelligence Command Center")
        self.geometry("1380x850")
        self.minsize(1080, 700)
        self.configure(fg_color=BG)

        self.is_listening = False
        self.busy = False
        self.activity_index = 0

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_workspace()
        self._animate_core()
        self._clock_tick()
        self._log("CORE INITIALIZED • LOCAL MODEL: QWEN 2.5", GREEN)
        self._log("VOICE ENGINE READY • EDGE TTS", CYAN)
        self._log("SECURE SESSION ACTIVE", GREEN)
        self.add_message("AKASH AI", "System online, Akash. Main ready hoon. Command enter karo ya microphone activate karo.")

    # ------------------------- SIDEBAR -------------------------
    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, width=245, corner_radius=0, fg_color=SIDEBAR)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        brand = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        brand.pack(fill="x", padx=22, pady=(26, 6))
        ctk.CTkLabel(brand, text="◈", text_color=CYAN, font=("Consolas", 30, "bold")).pack(side="left")
        ctk.CTkLabel(brand, text="AKASH", text_color=WHITE, font=("Segoe UI", 25, "bold")).pack(side="left", padx=(8, 0))
        ctk.CTkLabel(self.sidebar, text="A I   /   C O M M A N D", text_color=CYAN, font=("Consolas", 10, "bold")).pack(anchor="w", padx=26, pady=(0, 25))

        self._section_label("SYSTEM STATUS")
        status = ctk.CTkFrame(self.sidebar, fg_color=PANEL_2, corner_radius=14, border_width=1, border_color=BORDER)
        status.pack(fill="x", padx=14, pady=(8, 20))
        row = ctk.CTkFrame(status, fg_color="transparent")
        row.pack(fill="x", padx=13, pady=(13, 5))
        ctk.CTkLabel(row, text="●", text_color=GREEN, font=("Consolas", 13)).pack(side="left")
        ctk.CTkLabel(row, text="SYSTEM ONLINE", text_color=GREEN, font=("Consolas", 12, "bold")).pack(side="left", padx=7)
        ctk.CTkLabel(status, text="QWEN 2.5  /  LOCAL INFERENCE", text_color=MUTED, font=("Consolas", 9)).pack(anchor="w", padx=14, pady=(0, 12))

        self._section_label("QUICK ACCESS")
        self._nav_button("◷   CURRENT TIME", lambda: self._quick_send("abhi ka time batao"))
        self._nav_button("▦   TODAY'S DATE", lambda: self._quick_send("aaj ki date kya hai"))
        self._nav_button("⌁   ASK THE AI", lambda: self._focus_entry())
        self._nav_button("⌫   CLEAR SESSION", self.clear_chat)

        spacer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        self._section_label("SESSION")
        ctk.CTkLabel(self.sidebar, text="CREATED BY AKASH\nAKASH AI  /  BUILD 01.0", text_color="#526780", justify="left", font=("Consolas", 9)).pack(anchor="w", padx=22, pady=(8, 22))

    def _section_label(self, text):
        ctk.CTkLabel(self.sidebar, text=text, text_color="#5F7896", font=("Consolas", 10, "bold")).pack(anchor="w", padx=22, pady=(4, 2))

    def _nav_button(self, text, command):
        ctk.CTkButton(
            self.sidebar, text=text, command=command, height=42,
            anchor="w", fg_color="transparent", hover_color="#12243A",
            text_color="#B9CBE0", font=("Consolas", 11, "bold"),
            corner_radius=9, border_width=1, border_color=SIDEBAR
        ).pack(fill="x", padx=12, pady=3)

    # ------------------------- MAIN WORKSPACE -------------------------
    def _build_workspace(self):
        self.workspace = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.workspace.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.workspace.grid_columnconfigure(0, weight=1)
        self.workspace.grid_rowconfigure(2, weight=1)

        # Top HUD bar
        top = ctk.CTkFrame(self.workspace, fg_color=PANEL, corner_radius=13, border_width=1, border_color=BORDER, height=68)
        top.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 12))
        top.grid_propagate(False)
        left = ctk.CTkFrame(top, fg_color="transparent")
        left.pack(side="left", padx=18, pady=12)
        ctk.CTkLabel(left, text="CYBER INTELLIGENCE", text_color=WHITE, font=("Segoe UI", 17, "bold")).pack(anchor="w")
        ctk.CTkLabel(left, text="PERSONAL AI INTERFACE  /  ENCRYPTED LOCAL SESSION", text_color=MUTED, font=("Consolas", 9)).pack(anchor="w", pady=(2, 0))
        right = ctk.CTkFrame(top, fg_color="transparent")
        right.pack(side="right", padx=18, pady=12)
        self.clock_label = ctk.CTkLabel(right, text="--:--:--", text_color=CYAN, font=("Consolas", 18, "bold"))
        self.clock_label.pack(anchor="e")
        self.status_label = ctk.CTkLabel(right, text="● READY", text_color=GREEN, font=("Consolas", 10, "bold"))
        self.status_label.pack(anchor="e")

        # Core / visualizer region
        core_region = ctk.CTkFrame(self.workspace, fg_color="transparent", height=220)
        core_region.grid(row=1, column=0, sticky="ew", padx=20)
        core_region.grid_propagate(False)
        core_region.grid_columnconfigure(0, weight=1)
        self.core_canvas = tk.Canvas(core_region, width=230, height=170, bg=BG, highlightthickness=0)
        self.core_canvas.pack(side="left", padx=(20, 0), pady=5)
        core_info = ctk.CTkFrame(core_region, fg_color="transparent")
        core_info.pack(side="left", padx=25, pady=(35, 0))
        ctk.CTkLabel(core_info, text="AKASH AI", text_color=CYAN, font=("Segoe UI", 26, "bold")).pack(anchor="w")
        ctk.CTkLabel(core_info, text="YOUR INTELLIGENCE. YOUR ASSISTANT.", text_color="#A5B8D0", font=("Consolas", 10, "bold")).pack(anchor="w", pady=(4, 12))
        self.core_status = ctk.CTkLabel(core_info, text="CORE STATE  /  STANDBY", text_color=GREEN, font=("Consolas", 10))
        self.core_status.pack(anchor="w")
        ctk.CTkLabel(core_info, text="● LOCAL AI     ● VOICE ENGINE     ● READY", text_color="#526780", font=("Consolas", 9)).pack(anchor="w", pady=(8, 0))

        # Conversation + system console split
        content = ctk.CTkFrame(self.workspace, fg_color="transparent")
        content.grid(row=2, column=0, sticky="nsew", padx=20, pady=(2, 12))
        content.grid_columnconfigure(0, weight=3)
        content.grid_columnconfigure(1, weight=1)
        content.grid_rowconfigure(0, weight=1)

        chat_panel = ctk.CTkFrame(content, fg_color=PANEL, corner_radius=14, border_width=1, border_color=BORDER)
        chat_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        chat_panel.grid_columnconfigure(0, weight=1)
        chat_panel.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(chat_panel, text="◈  LIVE CONVERSATION", text_color="#9BB1CB", font=("Consolas", 11, "bold")).grid(row=0, column=0, sticky="w", padx=16, pady=13)
        self.chat_box = ctk.CTkTextbox(chat_panel, fg_color="#060D18", text_color=WHITE, font=("Segoe UI", 13), corner_radius=10, wrap="word", border_width=1, border_color="#172940")
        self.chat_box.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))
        self.chat_box.tag_config("user", foreground=CYAN)
        self.chat_box.tag_config("ai", foreground=GREEN)
        self.chat_box.tag_config("meta", foreground="#617A98")
        self.chat_box.configure(state="disabled")

        console_panel = ctk.CTkFrame(content, fg_color="#080F1B", corner_radius=14, border_width=1, border_color=BORDER)
        console_panel.grid(row=0, column=1, sticky="nsew")
        console_panel.grid_columnconfigure(0, weight=1)
        console_panel.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(console_panel, text="▸ SYSTEM LOG", text_color=CYAN, font=("Consolas", 11, "bold")).grid(row=0, column=0, sticky="w", padx=13, pady=13)
        self.log_box = ctk.CTkTextbox(console_panel, fg_color="#050A12", text_color="#8FA8C4", font=("Consolas", 9), corner_radius=8, wrap="word")
        self.log_box.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self.log_box.configure(state="disabled")

        # Input dock
        dock = ctk.CTkFrame(self.workspace, fg_color=PANEL, corner_radius=14, border_width=1, border_color=BORDER)
        dock.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 20))
        self.user_entry = ctk.CTkEntry(dock, height=48, placeholder_text="Enter command to AKASH AI...", font=("Segoe UI", 14), fg_color="#0A1423", border_color="#1D4262", corner_radius=10)
        self.user_entry.pack(side="left", fill="x", expand=True, padx=(12, 8), pady=12)
        self.user_entry.bind("<Return>", self.send_message)
        self.send_button = ctk.CTkButton(dock, text="TRANSMIT  ➤", width=125, height=48, command=self.send_message, fg_color=BLUE, hover_color="#125BD0", font=("Consolas", 11, "bold"), corner_radius=10)
        self.send_button.pack(side="left", padx=5, pady=12)
        self.mic_button = ctk.CTkButton(dock, text="◉  MIC", width=90, height=48, command=self.start_listening, fg_color="#073B36", hover_color="#0B5B4E", text_color=GREEN, font=("Consolas", 11, "bold"), corner_radius=10)
        self.mic_button.pack(side="left", padx=5, pady=12)
        self.clear_button = ctk.CTkButton(dock, text="RESET", width=70, height=48, command=self.clear_chat, fg_color="#1A2638", hover_color="#2A3A52", font=("Consolas", 10, "bold"), corner_radius=10)
        self.clear_button.pack(side="left", padx=(5, 12), pady=12)

    # ------------------------- VISUAL ANIMATION -------------------------
    def _animate_core(self):
        canvas = self.core_canvas
        canvas.delete("all")
        phase = self.activity_index % 12
        cx, cy = 112, 82
        # HUD crosshairs
        canvas.create_line(cx, 8, cx, 156, fill="#10253B", dash=(3, 5))
        canvas.create_line(25, cy, 200, cy, fill="#10253B", dash=(3, 5))
        # Rings subtly pulse
        for idx, radius in enumerate((34, 48, 62, 75)):
            pulse = (phase % 4) * 2 if idx == 0 else 0
            canvas.create_oval(cx-radius-pulse, cy-radius-pulse, cx+radius+pulse, cy+radius+pulse,
                               outline=("#00E5FF" if idx == 1 else "#164B70" if idx == 2 else "#10243C"),
                               width=2 if idx == 1 else 1)
        canvas.create_oval(cx-27, cy-27, cx+27, cy+27, fill="#073B5B", outline=CYAN, width=2)
        canvas.create_text(cx, cy, text="✦", fill=WHITE, font=("Segoe UI", 25, "bold"))
        # Small orbiting dots
        positions = [(cx-68, cy-25), (cx+63, cy-42), (cx+48, cy+55), (cx-52, cy+48)]
        for i, (x, y) in enumerate(positions):
            color = GREEN if (i + phase) % 3 == 0 else CYAN
            canvas.create_oval(x-3, y-3, x+3, y+3, fill=color, outline="")
        self.activity_index += 1
        self.after(180, self._animate_core)

    def _clock_tick(self):
        self.clock_label.configure(text=datetime.datetime.now().strftime("%H:%M:%S"))
        self.after(1000, self._clock_tick)

    # ------------------------- CHAT / LOG -------------------------
    def add_message(self, sender, message):
        self.chat_box.configure(state="normal")
        tag = "user" if sender == "YOU" else "ai"
        stamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.chat_box.insert("end", f"[{stamp}]  {sender}\n", tag)
        self.chat_box.insert("end", f"{message}\n\n", "body")
        self.chat_box.see("end")
        self.chat_box.configure(state="disabled")
        self._log(f"CHAT MESSAGE • {sender}", CYAN if sender == "YOU" else GREEN)

    def _log(self, message, color=None):
        # Color tag names are generated from the known palette, avoiding unsafe Tk font options.
        self.log_box.configure(state="normal")
        stamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.log_box.insert("end", f"[{stamp}]  {message}\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def set_status(self, status, color=GREEN):
        self.after(0, lambda: self.status_label.configure(text=f"● {status}", text_color=color))
        self.after(0, lambda: self.core_status.configure(text=f"CORE STATE  /  {status}", text_color=color))
        self.after(0, lambda: self._log(f"STATE CHANGE • {status}", color))

    def clear_chat(self):
        self.chat_box.configure(state="normal")
        self.chat_box.delete("1.0", "end")
        self.chat_box.configure(state="disabled")
        self._log("CHAT BUFFER CLEARED", AMBER)

    def _focus_entry(self):
        self.user_entry.focus_set()

    def _quick_send(self, message):
        if self.busy:
            return
        self.add_message("YOU", message)
        self.set_status("PROCESSING", AMBER)
        threading.Thread(target=self.process_message, args=(message,), daemon=True).start()

    # ------------------------- MESSAGE FLOW -------------------------
    def send_message(self, event=None):
        user_text = self.user_entry.get().strip()
        if not user_text or self.busy:
            return
        self.user_entry.delete(0, "end")
        self.add_message("YOU", user_text)
        self.set_status("PROCESSING", AMBER)
        threading.Thread(target=self.process_message, args=(user_text,), daemon=True).start()

    def process_message(self, user_text):
        self.busy = True
        self.after(0, lambda: self.send_button.configure(state="disabled"))
        self.after(0, lambda: self.user_entry.configure(state="disabled"))
        try:
            handled = akash.handle_time_date(user_text)
            if handled:
                # The backend's date/time handler already speaks its response.
                self._log("LOCAL DATE/TIME COMMAND HANDLED", GREEN)
            else:
                answer = akash.ask_akash_ai(user_text)
                self.set_status("SPEAKING", CYAN)
                self.after(0, lambda a=answer: self.add_message("AKASH AI", a))
                akash.speak(answer)
            self.set_status("READY", GREEN)
        except Exception as error:
            print("Frontend Error:", error)
            self._log(f"ERROR • {error}", PINK)
            self.set_status("ERROR", PINK)
        finally:
            self.busy = False
            self.after(0, lambda: self.send_button.configure(state="normal"))
            self.after(0, lambda: self.user_entry.configure(state="normal"))

    # ------------------------- MICROPHONE -------------------------
    def start_listening(self):
        if self.is_listening or self.busy:
            return
        self.is_listening = True
        self.mic_button.configure(state="disabled", fg_color="#6B1739")
        self.set_status("LISTENING", PINK)
        threading.Thread(target=self.listen_thread, daemon=True).start()

    def listen_thread(self):
        try:
            user_text = akash.listen()
            if user_text:
                self.after(0, lambda t=user_text: self.add_message("YOU", t))
                self.set_status("PROCESSING", AMBER)
                self.process_message(user_text)
            else:
                self.set_status("READY", GREEN)
        finally:
            self.is_listening = False
            self.after(0, lambda: self.mic_button.configure(state="normal", fg_color="#073B36"))
            self.set_status("READY", GREEN)


if __name__ == "__main__":
    app = AkashAIApp()
    app.mainloop()
