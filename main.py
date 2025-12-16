import tkinter as tk
from tkinter import colorchooser
from tkinter.ttk import Progressbar
import winsound
import json
import os
import random

# ================= CONFIG =================
APP_NAME = "Pomodoro Focus ULTRA STATS"
SETTINGS_FILE = "settings.json"

DEFAULT_SETTINGS = {
    "study": 25,
    "break": 5,
    "color": "#7fffd4",
    "sessions": 0,
    "zikr_progress": {}
}

BG_COLOR = "#0b0f14"
TEXT_COLOR = "#dfe6ee"
BTN_COLOR = "#1f2933"

ZIKR_GENERAL = "اذكر الله"
ZIKR_BREAK = [
    ("استغفر الله", 30),
    ("سبحان الله", 30),
    ("الحمد لله", 30),
    ("الله أكبر", 30),
]

# ================= SETTINGS =================
def load_settings():
    data = DEFAULT_SETTINGS.copy()
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data.update(json.load(f))
        except:
            pass
    if "zikr_progress" not in data:
        data["zikr_progress"] = {z[0]:0 for z in ZIKR_BREAK}
    return data

def save_settings():
    settings["study"] = int(study_entry.get())
    settings["break"] = int(break_entry.get())
    settings["color"] = current_color
    settings["sessions"] = sessions_count
    settings["zikr_progress"] = zikr_progress
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)

settings = load_settings()

# ================= STATE =================
study_minutes = settings["study"]
break_minutes = settings["break"]
current_color = settings["color"]
sessions_count = settings.get("sessions",0)
zikr_progress = settings.get("zikr_progress", {z[0]:0 for z in ZIKR_BREAK})

zikr_index = 0
zikr_count = 0
time_left = study_minutes * 60
mode = "study"
running = False
paused = False

# ================= UI =================
root = tk.Tk()
root.title(APP_NAME)
root.attributes("-fullscreen", True)
root.configure(bg=BG_COLOR)

# ================= Main Program =================

# Stats Label
stats_label = tk.Label(root, text="", font=("Arial",16), fg=TEXT_COLOR, bg=BG_COLOR)
stats_label.pack(side="top", pady=10)

# Zikr Labels
zikr_label = tk.Label(root, text=ZIKR_GENERAL, font=("Arial",48,"bold"), fg=TEXT_COLOR, bg=BG_COLOR)
zikr_progress_bar = Progressbar(root, length=600, mode="determinate")

# Timer Label
timer_label = tk.Label(root, font=("Consolas",240), fg=current_color, bg=BG_COLOR)
timer_label.pack(expand=True)

# Session Label
session_label = tk.Label(root, font=("Arial",16), fg=TEXT_COLOR, bg=BG_COLOR)
session_label.pack(pady=10)

# Settings Frame
settings_frame = tk.Frame(root, bg=BG_COLOR)
settings_frame.pack(pady=40)

tk.Label(settings_frame, text="Study (min)", fg=TEXT_COLOR, bg=BG_COLOR, font=("Arial", 18)).grid(row=0,column=0)
study_entry = tk.Entry(settings_frame, width=5, font=("Arial",18))
study_entry.insert(0, study_minutes)
study_entry.grid(row=0,column=1)

tk.Label(settings_frame, text="Break (min)", fg=TEXT_COLOR, bg=BG_COLOR, font=("Arial",18)).grid(row=0,column=2)
break_entry = tk.Entry(settings_frame, width=5, font=("Arial",18))
break_entry.insert(0, break_minutes)
break_entry.grid(row=0,column=3)

tk.Button(settings_frame, text="Apply", font=("Arial",14), bg=BTN_COLOR, fg="white", bd=0, command=lambda: apply_settings()).grid(row=1,column=0,columnspan=4,pady=15)

# Buttons
start_btn = tk.Button(root, text="▶ Start Session", font=("Arial",22), bg=BTN_COLOR, fg="white", bd=0, command=lambda: start_or_resume())
start_btn.pack(pady=25)
color_btn = tk.Button(root, text="🎨 Choose Timer Color", font=("Arial",15), bg=BTN_COLOR, fg="white", bd=0, command=lambda: choose_color())
color_btn.pack(pady=10)

pause_btn = tk.Button(root, text="⏸", font=("Arial",18), bg=BTN_COLOR, fg="white", bd=0, command=lambda: pause_session())
stop_btn = tk.Button(root, text="⛔", font=("Arial",18), bg=BTN_COLOR, fg="white", bd=0, command=lambda: stop_session())

# زر الخروج دائمًا ظاهر
exit_btn = tk.Button(root, text="❌ Exit", font=("Arial",18), bg="#ff4c4c", fg="white", bd=0, command=root.destroy)
exit_btn.place(relx=0.99, rely=0.01, anchor="ne")

# ================= Functions =================
def format_time(sec):
    return f"{sec//60:02}:{sec%60:02}"

def update_stats_label():
    text = " | ".join([f"{k}: {v}" for k,v in zikr_progress.items()])
    stats_label.config(text=text)

def update_break_zikr():
    global zikr_index, zikr_count
    while zikr_index < len(ZIKR_BREAK) and zikr_progress[ZIKR_BREAK[zikr_index][0]] >= ZIKR_BREAK[zikr_index][1]:
        zikr_index += 1
        zikr_count = 0
    if zikr_index >= len(ZIKR_BREAK):
        zikr_label.place_forget()
        zikr_progress_bar.place_forget()
        return
    text, total = ZIKR_BREAK[zikr_index]
    zikr_label.config(text=f"{text} ({zikr_progress[text]}/{total})")
    zikr_progress_bar["maximum"] = total
    zikr_progress_bar["value"] = zikr_progress[text]

def click_zikr(event=None):
    global zikr_index, zikr_count
    if mode != "break" or zikr_index >= len(ZIKR_BREAK):
        return
    winsound.Beep(random.choice([600,650,700,750]), random.choice([20,25,30]))
    zikr_count += 1
    text, total = ZIKR_BREAK[zikr_index]
    zikr_progress[text] = min(zikr_progress[text]+1, total)
    zikr_progress_bar["value"] = zikr_progress[text]
    update_stats_label()
    save_settings()
    if zikr_progress[text] >= total:
        zikr_index += 1
        zikr_count = 0
        update_break_zikr()

def start_break():
    global zikr_index, zikr_count
    zikr_index = 0
    zikr_count = 0
    update_break_zikr()
    zikr_label.place(relx=0.5, rely=0.06, anchor="center")
    zikr_progress_bar.place(relx=0.5, rely=0.12, anchor="center")
    root.bind("<Button-1>", click_zikr)

def end_break():
    zikr_label.place_forget()
    zikr_progress_bar.place_forget()
    root.unbind("<Button-1>")

def update_timer():
    global time_left, mode, sessions_count
    if running and not paused:
        if time_left > 0:
            time_left -= 1
        else:
            winsound.Beep(800, 900)
            if mode == "study":
                sessions_count += 1
                mode = "break"
                time_left = int(break_entry.get()) * 60
                start_break()
            else:
                mode = "study"
                time_left = int(study_entry.get()) * 60
                end_break()
    timer_label.config(text=format_time(time_left), fg=current_color)
    session_label.config(text=f"Sessions: {sessions_count}")
    update_stats_label()
    root.after(1000, update_timer)

def start_or_resume():
    global running, paused
    running = True
    paused = False
    settings_frame.pack_forget()
    start_btn.pack_forget()
    color_btn.pack_forget()
    session_label.pack_forget()
    stats_label.pack(side="top", pady=10)
    pause_btn.place(relx=0.95, rely=0.05, anchor="ne")
    stop_btn.place(relx=0.90, rely=0.05, anchor="ne")

def pause_session():
    global paused, running
    paused = True
    running = False
    pause_btn.place_forget()
    stop_btn.place_forget()
    start_btn.config(text="▶ Resume")
    start_btn.pack(pady=30)

def stop_session():
    global running, paused, time_left, mode
    running = False
    paused = False
    mode = "study"
    time_left = int(study_entry.get()) * 60
    save_settings()
    end_break()
    settings_frame.pack(pady=40)
    start_btn.config(text="▶ Start Session")
    start_btn.pack(pady=25)
    color_btn.pack(pady=10)
    session_label.pack(pady=10)
    pause_btn.place_forget()
    stop_btn.place_forget()

def choose_color():
    global current_color
    color = colorchooser.askcolor(title="اختيار لون التايمر")
    if color[1]:
        current_color = color[1]
        save_settings()

def apply_settings():
    global time_left
    save_settings()
    time_left = int(study_entry.get()) * 60

# ================= START =================
update_timer()
root.mainloop()
