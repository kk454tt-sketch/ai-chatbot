# AI Engineer Journey - Level Tracker (Window / GUI version)
# Chalane ke liye: python level_tracker_gui.py
# Yeh level_tracker.py wali hi progress.json file use karta hai,
# isliye dono ka progress ek hi rehta hai (dono ko ek hi folder mein rakho).

import json
import math
import os
import tkinter as tk
from datetime import date, timedelta
from tkinter import messagebox, ttk

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "progress.json")

DAILY_GOAL = 2.0   # roz ka target (ghante)
MIN_DAY = 0.5      # kharab din pe bhi itna karo to streak bachegi (ghante)
MAX_DAY = 4.0      # ek din mein isse zyada count nahi hoga (ghante)

# (level, naam, total ghante chahiye, milestone, reward)
# Rewards aap apne hisaab se badal sakte ho! (level_tracker.py mein bhi same rakhna)
LEVELS = [
    (1, "Starter", 0, "Pehla AI chatbot chalana", "Apna favourite snack"),
    (2, "Explorer", 20, "NumPy + Pandas basics", "Ek movie night"),
    (3, "Builder", 50, "Chatbot ko website ya app pe lagana", "Favourite khana (ghar ya bahar)"),
    (4, "Coder", 100, "GitHub pe pehla project daalna", "Naya game ya book (parents se pooch ke)"),
    (5, "ML Learner", 160, "scikit-learn se ek model banana", "Dosto ke saath outing"),
    (6, "Deep Learner", 240, "PyTorch + neural network basics", "Poora ek din chhutti (no study)"),
    (7, "LLM Engineer", 340, "RAG chatbot (PDF se sawal-jawab)", "Chhota gadget ya accessory (parents se pooch ke)"),
    (8, "Project Pro", 450, "AI agent ya Flutter AI app", "Special treat"),
    (9, "Deployer", 580, "Project internet pe live karna", "Apna pasandida course ya book"),
    (10, "AI Engineer", 720, "Portfolio taiyaar, job/freelance ke liye ready", "Bada reward: khud choose karo!"),
]

RULES = [
    "Roz ka target 2 ghante. Kharab din pe bhi kam se kam 30 minute karo, tab streak bachti hai.",
    "Sirf asli kaam count hota hai: code likhna, project banana, padhna. Roadmap ya plan dekhna/banana count nahi hota.",
    "Ek din mein max 4 ghante count honge. School/padhai, neend aur aaram pehle.",
    "Level tabhi badhega jab total ghante poore honge. Koi shortcut nahi.",
    "Reward tabhi claim hoga jab level cross ho jaye. Pehle se nahi.",
    "Din miss hua to streak 0 ho jaati hai, par level kabhi neeche nahi aata. Bas agle din wapas aao.",
    "Reward mein kuch mehnga lena ho to pehle parents se pooch lo.",
]


# ---------- Data (progress.json) ----------

def save(data):
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load():
    if os.path.exists(FILE):
        with open(FILE, encoding="utf-8") as f:
            return json.load(f)
    data = {"start": str(date.today()), "log": {}, "claimed": []}
    save(data)
    return data


def total_hours(data):
    return sum(data["log"].values())


def level_index(total):
    idx = 0
    for i, lvl in enumerate(LEVELS):
        if total >= lvl[2]:
            idx = i
    return idx


def streak(data):
    day = date.today()
    # aaj abhi kuch log nahi kiya to kal se ginna shuru karo
    if data["log"].get(str(day), 0) < MIN_DAY:
        day -= timedelta(days=1)
    count = 0
    while data["log"].get(str(day), 0) >= MIN_DAY:
        count += 1
        day -= timedelta(days=1)
    return count


# ---------- Window ----------

class App:
    def __init__(self, root):
        self.data = load()
        root.title("AI Engineer Journey")
        root.minsize(540, 600)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", rowheight=28)
        style.configure("Today.Horizontal.TProgressbar", background="#2e9e5b")
        style.configure("Level.Horizontal.TProgressbar", background="#3b82f6")

        tabs = ttk.Notebook(root)
        tabs.pack(fill="both", expand=True, padx=10, pady=10)
        home = ttk.Frame(tabs, padding=15)
        rewards = ttk.Frame(tabs, padding=15)
        rules = ttk.Frame(tabs, padding=15)
        tabs.add(home, text="Mera Level")
        tabs.add(rewards, text="Rewards")
        tabs.add(rules, text="Rules")

        self.build_home(home)
        self.build_rewards(rewards)
        self.build_rules(rules)
        self.refresh()

    # --- tab 1: Mera Level ---
    def build_home(self, f):
        bold = ("Segoe UI", 11, "bold")

        self.level_lbl = ttk.Label(f, font=("Segoe UI", 22, "bold"))
        self.level_lbl.pack(anchor="w")
        self.info_lbl = ttk.Label(f)
        self.info_lbl.pack(anchor="w", pady=(0, 15))

        ttk.Label(f, text="Aaj ka target", font=bold).pack(anchor="w")
        self.today_bar = ttk.Progressbar(f, style="Today.Horizontal.TProgressbar", maximum=100)
        self.today_bar.pack(fill="x", pady=4)
        self.today_lbl = ttk.Label(f)
        self.today_lbl.pack(anchor="w", pady=(0, 15))

        ttk.Label(f, text="Agla level", font=bold).pack(anchor="w")
        self.level_bar = ttk.Progressbar(f, style="Level.Horizontal.TProgressbar", maximum=100)
        self.level_bar.pack(fill="x", pady=4)
        self.next_lbl = ttk.Label(f, wraplength=480)
        self.next_lbl.pack(anchor="w")
        self.goal_lbl = ttk.Label(f, wraplength=480)
        self.goal_lbl.pack(anchor="w", pady=(4, 0))
        self.diff_lbl = ttk.Label(f, wraplength=480)
        self.diff_lbl.pack(anchor="w", pady=(4, 0))

        box = ttk.LabelFrame(f, text="Aaj ka time likho", padding=10)
        box.pack(fill="x", pady=15)
        row = ttk.Frame(box)
        row.pack(fill="x")
        ttk.Label(row, text="Minute:").pack(side="left")
        self.minutes = tk.StringVar()
        entry = ttk.Entry(row, textvariable=self.minutes, width=8)
        entry.pack(side="left", padx=8)
        entry.bind("<Return>", lambda e: self.log_time())
        ttk.Button(row, text="Time jodo", command=self.log_time).pack(side="left")
        self.honest = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            box,
            text="Yeh asli code/padhai ka time tha (roadmap dekhna nahi)",
            variable=self.honest,
        ).pack(anchor="w", pady=(8, 0))

        self.msg = ttk.Label(f, wraplength=480)
        self.msg.pack(anchor="w")

    def say(self, text, color):
        self.msg.config(text=text, foreground=color)

    def refresh(self):
        d = self.data
        today = date.today()
        day_no = (today - date.fromisoformat(d["start"])).days + 1
        total = total_hours(d)
        today_h = d["log"].get(str(today), 0)
        idx = level_index(total)
        num, name, need, _, _ = LEVELS[idx]

        self.level_lbl.config(text=f"Level {num}: {name}")
        self.info_lbl.config(
            text=f"Day {day_no}   |   {today}   |   Streak: {streak(d)} din   |   Total: {total:.1f} ghante"
        )
        self.today_bar["value"] = min(today_h / DAILY_GOAL, 1) * 100
        self.today_lbl.config(text=f"Aaj: {today_h:.1f} / {DAILY_GOAL:g} ghante")

        if idx < len(LEVELS) - 1:
            nxt = LEVELS[idx + 1]
            span = nxt[2] - need
            got = total - need
            left = nxt[2] - total
            days_left = math.ceil(left / DAILY_GOAL)
            eta = today + timedelta(days=days_left)
            self.level_bar["value"] = got / span * 100
            self.next_lbl.config(
                text=f"Level {nxt[0]} ({nxt[1]}) tak: {got / span * 100:.0f}%   |   "
                     f"baaki {left:.1f} ghante (lagbhag {days_left} din, {eta})"
            )
            self.goal_lbl.config(text=f"Agla goal: {nxt[3]}")
        else:
            self.level_bar["value"] = 100
            self.next_lbl.config(text="MAX LEVEL!")
            self.goal_lbl.config(text="Aap AI Engineer ban gaye!")

        extra = ""
        if day_no > 1:
            diff = (total - today_h) - (day_no - 1) * DAILY_GOAL
            if diff >= 0:
                extra = f"Kal tak ka hisaab: target se {diff:.1f} ghante aage"
            else:
                extra = f"Kal tak ka hisaab: target se {-diff:.1f} ghante peeche (koi baat nahi, aaj se pakdo)"
        if streak(d) == 0 and d["log"]:
            extra += "\nStreak 0 hai. Aaj sirf 30 minute karke wapas shuru karo."
        self.diff_lbl.config(text=extra)

        self.fill_rewards()

    def log_time(self):
        today = str(date.today())
        done = self.data["log"].get(today, 0)
        room = MAX_DAY - done
        if room <= 0:
            self.say(f"Rule: aaj ke max {MAX_DAY:g} ghante ho chuke. Ab aaram karo, kal milte hain!", "red")
            return

        try:
            minutes = int(self.minutes.get())
        except ValueError:
            self.say("Minute mein sirf number likho, jaise 30.", "red")
            return
        if minutes <= 0:
            self.say("0 se zyada minute likho.", "red")
            return
        if not self.honest.get():
            self.say("Rule: sirf asli kaam count hota hai. Sach ho to box tick karo.", "red")
            return

        hours = minutes / 60
        note = ""
        if hours > room:
            hours = room
            note = f"  (Rule: max {MAX_DAY:g} ghante/din, isliye sirf {room * 60:.0f} minute jude)"

        before = level_index(total_hours(self.data))
        self.data["log"][today] = round(done + hours, 4)
        save(self.data)
        after = level_index(total_hours(self.data))

        self.minutes.set("")
        self.honest.set(False)
        self.say(f"{hours * 60:.0f} minute jud gaye!{note}", "#1a7f43")
        self.refresh()

        for i in range(before + 1, after + 1):
            num, name, _, _, reward = LEVELS[i]
            messagebox.showinfo(
                "LEVEL UP!",
                f"Level {num}: {name}\n\nReward unlock hua: {reward}\n\nRewards tab mein claim karo.",
            )

    # --- tab 2: Rewards ---
    def build_rewards(self, f):
        cols = ("level", "reward", "status")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=10, selectmode="browse")
        self.tree.heading("level", text="Level")
        self.tree.heading("reward", text="Reward")
        self.tree.heading("status", text="Status")
        self.tree.column("level", width=130)
        self.tree.column("reward", width=250)
        self.tree.column("status", width=120)
        self.tree.tag_configure("open", foreground="#1a7f43")
        self.tree.tag_configure("done", foreground="#888888")
        self.tree.pack(fill="both", expand=True)
        ttk.Button(f, text="Chuna hua reward claim karo", command=self.claim).pack(pady=10)

    def fill_rewards(self):
        idx = level_index(total_hours(self.data))
        self.tree.delete(*self.tree.get_children())
        for i, (num, name, need, _, reward) in enumerate(LEVELS):
            if num in self.data["claimed"]:
                status, tag = "Claim ho gaya", "done"
            elif i <= idx:
                status, tag = "UNLOCKED!", "open"
            else:
                status, tag = f"Locked ({need} ghante)", ""
            self.tree.insert(
                "", "end", iid=str(num),
                values=(f"{num}. {name}", reward, status),
                tags=(tag,) if tag else (),
            )

    def claim(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Reward", "Pehle list mein se ek reward chuno.")
            return
        n = int(sel[0])
        idx = level_index(total_hours(self.data))
        if n - 1 > idx:
            messagebox.showwarning("Locked", "Rule: reward tabhi milega jab level cross karo. Abhi locked hai!")
        elif n in self.data["claimed"]:
            messagebox.showinfo("Reward", "Yeh reward pehle hi claim ho chuka hai.")
        else:
            self.data["claimed"].append(n)
            save(self.data)
            self.fill_rewards()
            messagebox.showinfo("Claim ho gaya!", f"Enjoy: {LEVELS[n - 1][4]}")

    # --- tab 3: Rules ---
    def build_rules(self, f):
        for i, rule in enumerate(RULES, 1):
            ttk.Label(f, text=f"{i}. {rule}", wraplength=480, justify="left").pack(anchor="w", pady=4)


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()