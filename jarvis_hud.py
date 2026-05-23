# ============================================
#   JARVIS - Iron Man HUD Style Interface
#   Full Screen HUD + Voice + AI Brain
# ============================================
from dotenv import load_dotenv
load_dotenv()
import tkinter as tk
from tkinter import scrolledtext
import threading
import speech_recognition as sr
import sounddevice as sd
import scipy.io.wavfile as wav
import datetime
import webbrowser
import random
from gtts import gTTS
from groq import Groq
import os
API_KEY = os.environ.get("GROQ_API_KEY", "")

# ---- COLORS ----
BG       = "#000d0d"
CYAN     = "#00ffff"
ORANGE   = "#ff6600"
GREEN    = "#00ff88"
DIMCYAN  = "#003333"
DARKCYAN = "#001a1a"
DIMTEXT  = "#004444"

# ---- SETUP AI ----
client = Groq(api_key=API_KEY)
conversation_history = [
    {
        "role": "system",
        "content": """You are Jarvis, a helpful personal AI assistant like in Iron Man.
        Speak in short clear sentences. Be smart, friendly and professional.
        Keep answers under 3 sentences for voice output."""
    }
]

# ============================================
#   CORE FUNCTIONS
# ============================================

def speak(text):
    log_chat(f"JARVIS: {text}", "jarvis")
    def run():
        try:
            from gtts import gTTS
            from playsound import playsound
            tts = gTTS(text=text, lang='en', slow=False)
            tts.save("jarvis_reply.mp3")
            playsound("jarvis_reply.mp3")
        except Exception as e:
            print(f"Voice error: {e}")
    threading.Thread(target=run, daemon=True).start()

def listen():
    log_chat("SYSTEM: Listening... speak now (5 seconds)", "system")
    set_status("LISTENING...", "LISTEN")
    voice_btn.config(text="■  STOP LISTENING", fg="#ff4444")

    duration = 5
    sample_rate = 16000
    recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=1, dtype='int16')
    sd.wait()
    wav.write("temp_audio.wav", sample_rate, recording)

    recognizer = sr.Recognizer()
    with sr.AudioFile("temp_audio.wav") as source:
        audio = recognizer.record(source)

    try:
        text = recognizer.recognize_google(audio)
        log_chat(f"YOU: {text}", "user")
        set_status("PROCESSING...", "THINK")
        voice_btn.config(text="◆  ACTIVATE VOICE INPUT  ◆", fg=ORANGE)
        return text.lower()
    except sr.UnknownValueError:
        speak("Sorry, I did not catch that.")
        voice_btn.config(text="◆  ACTIVATE VOICE INPUT  ◆", fg=ORANGE)
        set_status("SYSTEM ONLINE", "READY")
        return ""
    except sr.RequestError:
        speak("Internet connection issue.")
        voice_btn.config(text="◆  ACTIVATE VOICE INPUT  ◆", fg=ORANGE)
        set_status("SYSTEM ONLINE", "READY")
        return ""

def ask_ai(question):
    conversation_history.append({"role": "user", "content": question})
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=conversation_history,
        max_tokens=150
    )
    answer = response.choices[0].message.content
    conversation_history.append({"role": "assistant", "content": answer})
    return answer

def respond(command):
    if "bye" in command or "exit" in command or "quit" in command:
        speak("Goodbye! Have a wonderful day!")
        root.after(3000, root.destroy)
        return False
    elif "time" in command:
        now = datetime.datetime.now()
        speak(f"The current time is {now.strftime('%I:%M %p')}")
    elif "date" in command:
        now = datetime.datetime.now()
        speak(f"Today is {now.strftime('%B %d, %Y')}")
    elif "weather" in command:
        speak("Opening weather for Hyderabad!")
        webbrowser.open("https://wttr.in/Hyderabad")
    elif "joke" in command:
        speak("Let me think of one...")
        joke = ask_ai("Tell me a very short funny joke in 2 lines only")
        speak(joke)
    elif "news" in command:
        speak("Opening the latest news!")
        webbrowser.open("https://news.google.com")
    elif "open youtube" in command:
        speak("Opening YouTube!")
        webbrowser.open("https://www.youtube.com")
    elif "open google" in command:
        speak("Opening Google!")
        webbrowser.open("https://www.google.com")
    elif "open whatsapp" in command:
        speak("Opening WhatsApp!")
        webbrowser.open("https://web.whatsapp.com")
    elif "open instagram" in command:
        speak("Opening Instagram!")
        webbrowser.open("https://www.instagram.com")
    elif "open spotify" in command:
        speak("Opening Spotify!")
        webbrowser.open("https://open.spotify.com")
    elif "search" in command:
        query = command.replace("search", "").strip()
        speak(f"Searching for {query}")
        webbrowser.open(f"https://www.google.com/search?q={query}")
    # SCREENSHOT
    elif "screenshot" in command or "take screenshot" in command:
        from PIL import ImageGrab
        import os
        now = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{now}.png"
        screenshot = ImageGrab.grab()
        screenshot.save(filename)
        speak(f"Screenshot saved as {filename}")
        log_chat(f"SYSTEM: Screenshot saved: {filename}", "system")

    # OPEN NOTEPAD
    elif "open notepad" in command:
        import os
        os.system("notepad")
        speak("Opening Notepad!")

    # OPEN CALCULATOR
    elif "open calculator" in command:
        import os
        os.system("calc")
        speak("Opening Calculator!")

    # OPEN FILE EXPLORER
    elif "open files" in command or "file explorer" in command:
        import os
        os.system("explorer")
        speak("Opening File Explorer!")

    # VOLUME CONTROL
    elif "volume up" in command:
        import subprocess
        subprocess.call(["nircmd.exe", "changesysvolume", "5000"])
        speak("Volume increased!")

    elif "volume down" in command:
        import subprocess
        subprocess.call(["nircmd.exe", "changesysvolume", "-5000"])
        speak("Volume decreased!")

    # BATTERY STATUS
    elif "battery" in command:
        try:
            import psutil
            battery = psutil.sensors_battery()
            percent = battery.percent
            plugged = "plugged in" if battery.power_plugged else "on battery"
            speak(f"Battery is at {percent:.0f} percent and {plugged}")
        except:
            speak("Could not read battery status.")

    # SYSTEM INFO
    elif "system info" in command or "system status" in command:
        try:
            import psutil
            cpu = psutil.cpu_percent()
            ram = psutil.virtual_memory().percent
            speak(f"CPU usage is {cpu} percent. RAM usage is {ram} percent.")
        except:
            speak("Could not read system information.")

    # LOCK COMPUTER
    elif "lock" in command and "computer" in command:
        import os
        speak("Locking your computer!")
        os.system("rundll32.exe user32.dll,LockWorkStation")

    # SHUTDOWN
    elif "shutdown" in command:
        speak("Shutting down in 10 seconds. Say cancel to stop.")
        import os
        os.system("shutdown /s /t 10")

    # CANCEL SHUTDOWN
    elif "cancel shutdown" in command:
        import os
        os.system("shutdown /a")
        speak("Shutdown cancelled!")

    # RESTART
    elif "restart" in command:
        speak("Restarting in 10 seconds!")
        import os
        os.system("shutdown /r /t 10")

    # IP ADDRESS
    elif "ip address" in command or "my ip" in command:
        import socket
        ip = socket.gethostbyname(socket.gethostname())
        speak(f"Your IP address is {ip}")

    # TELL ME ABOUT
    elif "tell me about" in command:
        topic = command.replace("tell me about", "").strip()
        speak(f"Let me look up {topic} for you.")
        answer = ask_ai(f"Tell me briefly about {topic} in 2-3 sentences")
        speak(answer)
    else:
        speak("Let me think about that...")
        answer = ask_ai(command)
        speak(answer)
    set_status("SYSTEM ONLINE", "READY")
    return True

# ============================================
#   GUI HELPERS
# ============================================

query_count = [0]
start_time = datetime.datetime.now()

def log_chat(message, sender):
    chat_box.config(state=tk.NORMAL)
    if sender == "jarvis":
        chat_box.insert(tk.END, f"{message}\n", "jarvis")
    elif sender == "user":
        chat_box.insert(tk.END, f"{message}\n", "user")
    else:
        chat_box.insert(tk.END, f"{message}\n", "system")
    chat_box.config(state=tk.DISABLED)
    chat_box.see(tk.END)
    if sender == "user":
        query_count[0] += 1
        query_val.config(text=str(query_count[0]))

def set_status(txt, core="READY"):
    status_label.config(text=txt)
    core_status.config(text=core)

def update_clock():
    now = datetime.datetime.now()
    clock_label.config(text=now.strftime("%H:%M:%S"))
    date_label.config(text=now.strftime("%b %d").upper())
    elapsed = datetime.datetime.now() - start_time
    total_secs = int(elapsed.total_seconds())
    h, rem = divmod(total_secs, 3600)
    m, s = divmod(rem, 60)
    uptime_label.config(text=f"{h:02d}:{m:02d}:{s:02d}")
    root.after(1000, update_clock)

def start_listening():
    voice_btn.config(state=tk.DISABLED)
    def run():
        command = listen()
        if command:
            respond(command)
        voice_btn.config(state=tk.NORMAL)
    threading.Thread(target=run, daemon=True).start()

def send_text(event=None):
    command = text_input.get().strip().lower()
    if not command:
        return
    log_chat(f"YOU: {command}", "user")
    text_input.delete(0, tk.END)
    set_status("PROCESSING...", "THINK")
    threading.Thread(target=respond, args=(command,), daemon=True).start()

def quick_cmd(cmd):
    log_chat(f"YOU: {cmd}", "user")
    set_status("PROCESSING...", "THINK")
    threading.Thread(target=respond, args=(cmd,), daemon=True).start()

def make_label(parent, text, fg=None, font=None, bg=None, anchor="w", **kw):
    return tk.Label(parent, text=text, fg=fg or CYAN, bg=bg or BG,
                    font=font or ("Courier", 9), anchor=anchor, **kw)

def make_frame(parent, bg=None, **kw):
    return tk.Frame(parent, bg=bg or BG, **kw)

def stat_box(parent, label, value, sub="", val_size=16):
    f = make_frame(parent, bg=DARKCYAN, bd=0)
    f.pack(fill=tk.X, pady=3)
    make_label(f, label, fg=DIMTEXT, bg=DARKCYAN, font=("Courier", 7)).pack(fill=tk.X, padx=4, pady=(3,0))
    val_lbl = make_label(f, value, fg=CYAN, bg=DARKCYAN, font=("Courier", val_size, "bold"))
    val_lbl.pack(fill=tk.X, padx=6)
    if sub:
        make_label(f, sub, fg=ORANGE, bg=DARKCYAN, font=("Courier", 7)).pack(fill=tk.X, padx=4, pady=(0,3))
    tk.Frame(f, bg=CYAN, height=1).pack(fill=tk.X)
    return val_lbl

# ============================================
#   BUILD THE WINDOW
# ============================================

root = tk.Tk()
root.title("J.A.R.V.I.S - HUD Interface")
root.geometry("1100x720")
root.configure(bg=BG)
root.resizable(True, True)

# ---- TOP BAR ----
top = make_frame(root)
top.pack(fill=tk.X, padx=0)
tk.Frame(top, bg=CYAN, height=1).pack(fill=tk.X)
top_inner = make_frame(top)
top_inner.pack(fill=tk.X, padx=16, pady=6)

# Title
title_f = make_frame(top_inner)
title_f.pack(side=tk.LEFT)
tk.Label(title_f, text="J.A.R.V.I.S", font=("Courier", 24, "bold"), fg=CYAN, bg=BG).pack(anchor="w")
tk.Label(title_f, text="STARK INDUSTRIES // AUTHORIZED", font=("Courier", 7), fg=DIMTEXT, bg=BG).pack(anchor="w")

# Clock center
clock_f = make_frame(top_inner)
clock_f.pack(side=tk.LEFT, expand=True)
date_label = tk.Label(clock_f, text="--", font=("Courier", 14, "bold"), fg=ORANGE, bg=BG)
date_label.pack()
clock_label = tk.Label(clock_f, text="--:--:--", font=("Courier", 20, "bold"), fg=CYAN, bg=BG)
clock_label.pack()

# Tasks
task_f = make_frame(top_inner)
task_f.pack(side=tk.RIGHT)
tk.Label(task_f, text="TASKS FOR TODAY", font=("Courier", 7), fg=DIMTEXT, bg=BG).pack(anchor="e")
for t in ["■ FINISH JARVIS PROJECT", "■ TEST VOICE COMMANDS", "■ CHECK AI RESPONSES"]:
    tk.Label(task_f, text=t, font=("Courier", 8), fg=CYAN, bg=BG).pack(anchor="e")

tk.Frame(root, bg=CYAN, height=1).pack(fill=tk.X)

# ---- MAIN AREA ----
main = make_frame(root)
main.pack(fill=tk.BOTH, expand=True)

# LEFT PANEL
left = make_frame(main, bg=DARKCYAN, width=200)
left.pack(side=tk.LEFT, fill=tk.Y, padx=0)
left.pack_propagate(False)
tk.Frame(left, bg=CYAN, width=1).pack(side=tk.RIGHT, fill=tk.Y)

left_inner = make_frame(left, bg=DARKCYAN)
left_inner.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

make_label(left_inner, "◈ SYSTEM MONITOR", fg=DIMTEXT, bg=DARKCYAN, font=("Courier", 8)).pack(anchor="w", pady=(0,4))
stat_box(left_inner, "CPU USAGE", "18%", "CORE i7 // 8 CORES")
stat_box(left_inner, "MEMORY", "8.2 GB", "63% UTILIZED")
stat_box(left_inner, "DISK", "971 GB", "526 GB FREE")
stat_box(left_inner, "AI ENGINE", "LLAMA 3.3", "70B VERSATILE")
query_val = stat_box(left_inner, "QUERIES", "0", "THIS SESSION")
stat_box(left_inner, "POWER CORE", "98.7%", "ARC REACTOR IV")

# CENTER
center = make_frame(main)
center.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

# Rings canvas
ring_canvas = tk.Canvas(center, bg=BG, height=220, highlightthickness=0)
ring_canvas.pack(fill=tk.X, pady=(10, 0))

def draw_rings():
    ring_canvas.delete("all")
    w = ring_canvas.winfo_width()
    cx = w // 2
    cy = 110
    sizes = [100, 86, 72, 58, 44, 30]
    colors = [CYAN, "#004444", ORANGE, "#002222", CYAN, "#333300"]
    for i, (sz, col) in enumerate(zip(sizes, colors)):
        ring_canvas.create_oval(cx-sz, cy-sz, cx+sz, cy+sz, outline=col, width=1 if i % 2 else 2)
    # Core circle
    ring_canvas.create_oval(cx-22, cy-22, cx+22, cy+22, outline=CYAN, fill="#001a1a", width=2)
    ring_canvas.create_text(cx, cy-6, text="JARVIS", fill=CYAN, font=("Courier", 7))
    core_txt = ring_canvas.create_text(cx, cy+6, text="READY", fill=ORANGE, font=("Courier", 8, "bold"), tags="core")
    # Labels around outer ring
    for angle, label in [(0,"XTRA"),(90,"USB3"),(180,"DESK"),(270,"CHRM")]:
        import math
        rad = math.radians(angle)
        lx = cx + 108 * math.sin(rad)
        ly = cy - 108 * math.cos(rad)
        ring_canvas.create_text(lx, ly, text=label, fill=DIMTEXT, font=("Courier", 7))

ring_canvas.bind("<Configure>", lambda e: draw_rings())
root.after(300, draw_rings)

# Animate rings
angle = [0]
def rotate_rings():
    try:
        w = ring_canvas.winfo_width()
        cx = w // 2
        cy = 110
        import math
        angle[0] = (angle[0] + 1) % 360
        ring_canvas.delete("dot")
        for a_off, col in [(0, CYAN), (120, ORANGE), (240, CYAN)]:
            a = math.radians(angle[0] + a_off)
            x = cx + 100 * math.sin(a)
            y = cy - 100 * math.cos(a)
            ring_canvas.create_oval(x-4, y-4, x+4, y+4, fill=col, outline="", tags="dot")
        root.after(30, rotate_rings)
    except:
        pass
root.after(500, rotate_rings)

# Status bar
status_f = make_frame(center)
status_f.pack(fill=tk.X, padx=16, pady=4)
tk.Label(status_f, text="●", fg=GREEN, bg=BG, font=("Courier", 10)).pack(side=tk.LEFT, padx=(0,4))
status_label = tk.Label(status_f, text="SYSTEM ONLINE", fg=GREEN, bg=BG, font=("Courier", 10))
status_label.pack(side=tk.LEFT)
core_status = tk.Label(status_f, text="READY", fg=ORANGE, bg=BG, font=("Courier", 10))
core_status.pack(side=tk.RIGHT)

# Chat area
make_label(center, "◈ COMMAND INTERFACE", fg=DIMTEXT, font=("Courier", 8)).pack(anchor="w", padx=16, pady=(4,2))

chat_box = scrolledtext.ScrolledText(
    center, bg="#001111", fg=CYAN, font=("Courier", 11),
    state=tk.DISABLED, wrap=tk.WORD, relief=tk.FLAT, height=10,
    insertbackground=CYAN
)
chat_box.pack(fill=tk.BOTH, expand=True, padx=16)
chat_box.tag_config("jarvis", foreground=CYAN)
chat_box.tag_config("user", foreground=ORANGE)
chat_box.tag_config("system", foreground=DIMTEXT)

# Input row
inp_f = make_frame(center)
inp_f.pack(fill=tk.X, padx=16, pady=(6,4))
text_input = tk.Entry(inp_f, bg=DARKCYAN, fg=CYAN, font=("Courier", 12),
                      insertbackground=CYAN, relief=tk.FLAT, bd=4)
text_input.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=6)
text_input.bind("<Return>", send_text)
tk.Button(inp_f, text="SEND", font=("Courier", 10, "bold"), bg=DIMCYAN, fg=CYAN,
          activebackground=CYAN, activeforeground=BG, relief=tk.FLAT,
          padx=14, pady=6, cursor="hand2", command=send_text).pack(side=tk.RIGHT, padx=(6,0))

# Voice button
voice_btn = tk.Button(center, text="◆  ACTIVATE VOICE INPUT  ◆",
                      font=("Courier", 11, "bold"), bg=DARKCYAN, fg=ORANGE,
                      activebackground=ORANGE, activeforeground=BG,
                      relief=tk.FLAT, pady=8, cursor="hand2", command=start_listening)
voice_btn.pack(fill=tk.X, padx=16, pady=4)

# Quick command buttons
quick_f = make_frame(center)
quick_f.pack(pady=4)
quick_cmds = [
    ("⏱ TIME", "what time is it"),
    ("😂 JOKE", "tell me a joke"),
    ("🌤 WEATHER", "weather"),
    ("📰 NEWS", "news"),
    ("▶ YOUTUBE", "open youtube"),
    ("🌐 GOOGLE", "open google"),
]
for i, (label, cmd) in enumerate(quick_cmds):
    tk.Button(quick_f, text=label, font=("Courier", 9), bg=DARKCYAN, fg=CYAN,
              activebackground=CYAN, activeforeground=BG, relief=tk.FLAT,
              padx=10, pady=4, cursor="hand2",
              command=lambda c=cmd: quick_cmd(c)).grid(row=0, column=i, padx=3)

# RIGHT PANEL
right = make_frame(main, bg=DARKCYAN, width=200)
right.pack(side=tk.RIGHT, fill=tk.Y)
right.pack_propagate(False)
tk.Frame(right, bg=CYAN, width=1).pack(side=tk.LEFT, fill=tk.Y)

right_inner = make_frame(right, bg=DARKCYAN)
right_inner.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)

make_label(right_inner, "◈ ENVIRONMENT", fg=DIMTEXT, bg=DARKCYAN, font=("Courier", 8)).pack(anchor="w", pady=(0,4))

# Weather box
w_box = make_frame(right_inner, bg="#001a00")
w_box.pack(fill=tk.X, pady=3)
tk.Frame(w_box, bg=GREEN, height=1).pack(fill=tk.X)
make_label(w_box, "LOCATION // HYDERABAD", fg=DIMTEXT, bg="#001a00", font=("Courier", 7)).pack(anchor="w", padx=4, pady=(3,0))
tk.Label(w_box, text="34°C", font=("Courier", 22, "bold"), fg=ORANGE, bg="#001a00").pack(anchor="w", padx=6)
make_label(w_box, "PARTLY CLOUDY", fg=GREEN, bg="#001a00", font=("Courier", 8)).pack(anchor="w", padx=4, pady=(0,3))
tk.Frame(w_box, bg=GREEN, height=1).pack(fill=tk.X)

stat_box(right_inner, "FORECAST", "35°C SUNNY", "TOMORROW: 33°C CLOUDY")
stat_box(right_inner, "INTERNET", "ONLINE", "GROQ API CONNECTED", val_size=12)
uptime_label = stat_box(right_inner, "UPTIME", "00:00:00", "SESSION TIME")
stat_box(right_inner, "VOICE ENGINE", "GTTS READY", "PYGAME ACTIVE", val_size=11)
stat_box(right_inner, "THREAT LEVEL", "NONE", "ALL CLEAR // SECURE", val_size=12)

# ---- BOTTOM BAR ----
tk.Frame(root, bg=CYAN, height=1).pack(fill=tk.X)
bot = make_frame(root)
bot.pack(fill=tk.X, padx=16, pady=6)
tk.Label(bot, text="●", fg=GREEN, bg=BG, font=("Courier", 9)).pack(side=tk.LEFT)
tk.Label(bot, text="STARK INDUSTRIES v4.0", fg=DIMTEXT, bg=BG, font=("Courier", 8)).pack(side=tk.LEFT, padx=8)
tk.Label(bot, text="DURGA // AUTHORIZED USER", fg=DIMTEXT, bg=BG, font=("Courier", 8)).pack(side=tk.RIGHT)

# ============================================
#   START JARVIS
# ============================================

update_clock()
log_chat("SYSTEM: Initializing J.A.R.V.I.S HUD...", "system")
log_chat("SYSTEM: All systems operational.", "system")

def startup():
    speak("Good day. Jarvis HUD interface is now online. How may I assist you?")

threading.Thread(target=startup, daemon=True).start()

root.mainloop()