"""Voluntary practice on invented research dilemmas. No chat or observer inputs."""
import sqlite3
import tkinter as tk
from tkinter import messagebox
from . import ACTIONS, Companion
from .local import local_path, request

# Preserve card IDs across releases. New meanings need new IDs.
SITUATIONS = {
    "c1": "A surprising first result",
    "c2": "Two explanations fit",
    "c3": "A skill might travel",
    "c4": "An improvement has a cost",
}
CARDS = {
    "n11": ("c1", "A walker", "One walker invents a sideways hop on its very first hill."),
    "n22": ("c2", "A sketch", "A drawn dot follows a wing. It could be attached to the wing or following its colour."),
    "n33": ("c3", "A listener", "A listener spots missing words. The same timing signal might reveal a missing footstep."),
    "n44": ("c4", "A garden", "A new root spreads twice as far but takes twice as long to recover from damage."),
    "n12": ("c2", "A walker", "A walker turns at the edge of a shadow. Both the light and the slope change there."),
    "n23": ("c3", "A sketch", "A drawing tool can keep a stripe attached to a moving tail. A motion simulator needs the same operation."),
    "n34": ("c4", "A listener", "A listener recognises faint calls more often but now jumps at echoes."),
    "n41": ("c1", "A garden", "One artificial vine grows a spiral in an otherwise empty room."),
    "n13": ("c3", "A walker", "A balance reflex works on six legs. A two-legged body has matching sensors."),
    "n24": ("c4", "A sketch", "A smaller brush preserves thin lines but fills gaps the artist left open."),
    "n31": ("c1", "A listener", "Once, a listener anticipates a call that never comes."),
    "n42": ("c2", "A garden", "The shoots lean east. The heat source and the lamp are both on that side."),
    "n14": ("c4", "A walker", "A faster gait covers more ground but misses some food along the way."),
    "n21": ("c1", "A sketch", "After a single lesson, a drawing tool repeats a tiny asymmetry on both wings."),
    "n32": ("c2", "A listener", "A listener responds to one voice. It is also the only voice speaking slowly."),
    "n43": ("c3", "A garden", "A branching rule grows roots around stones. It might help route signals around damaged tissue."),
}
MOVES = {
    "explore": "Try a new variation and see what happens.",
    "challenge": "Design a test that could prove my explanation wrong.",
    "consolidate": "Save a reproducible example for the next experiment.",
    "demonstrate": "Make a small toy so someone else can try it.",
}


def forecast(path, key, menu=ACTIONS):
    return request(path, "forecast", key, CARDS[key][0], *menu)


def advice(events, context, *, by_subject=False):
    model = Companion()
    for row in sorted(events, key=lambda x: x["revealed"] or 0):
        group = CARDS[row["id"]][1] if by_subject else row["context"]
        if group == context and row["choice"]:
            model.observe(context, row["choice"])
    return model.explain(context, ACTIONS)


class Practice:
    def __init__(self, root, path):
        self.root, self.path = root, path
        root.title("Thiago  /  Research choices")
        root.configure(bg="#f5f0e5")
        self.panel = tk.Frame(root, bg="#f5f0e5", padx=24, pady=16)
        self.panel.pack(fill="both", expand=True)
        self.home()

    def text(self, value, size=11):
        tk.Label(self.panel, text=value, wraplength=570, justify="left", anchor="w",
                 bg="#f5f0e5", fg="#183c39", font=("Segoe UI", size)).pack(fill="x", pady=4)

    def button(self, title, action):
        def guarded():
            try:
                action()
            except (ValueError, OSError, sqlite3.Error):
                messagebox.showerror("Thiago", "Could not apply that change. Close and reopen the practice window.")
                self.root.destroy()
        tk.Button(self.panel, text=title, command=guarded, anchor="w", wraplength=560,
                  bg="#164d49", fg="white", padx=12, pady=5, relief="flat",
                  font=("Segoe UI", 11)).pack(fill="x", pady=3)

    def page(self, title):
        for item in self.panel.winfo_children():
            item.destroy()
        self.text(title, 18)

    def home(self):
        data = request(self.path, "inspect")
        events = data["events"]
        self.page("What would you try next?")
        self.text("16 invented dilemmas. Pick your next research move. I will hide my guess until you choose. No action will run.")
        self.text("Private to this device. Practice saves card IDs, menus, forecasts and answers in an unencrypted local file. No chat import or network. You can skip, correct or erase.")
        if data["enabled"]:
            self.text(f"{sum(bool(e['choice']) for e in events)} of {len(CARDS)} answered")
            self.button("Practice", lambda: self.next_card(set()))
            self.button("Ask by situation", self.consult)
            self.button("Ask by subject", lambda: self.consult(True))
            self.button("Disable practice and keep past answers", lambda: self.change("disable"))
        else:
            self.button("Enable private practice on this device", lambda: self.change("enable"))
        if events:
            self.button("Review answers", lambda: self.review(0))
            self.button("Erase practice data", self.erase)
        self.button("Close", self.root.destroy)

    def change(self, *args):
        request(self.path, *args)
        self.home()

    def erase(self):
        if messagebox.askyesno("Erase practice", "Delete all practice answers and forecasts and disable practice?"):
            self.change("erase", "ALL")

    def next_card(self, skipped):
        events = {e["id"]: e for e in request(self.path, "inspect")["events"]}
        key = next((k for k in CARDS if k not in skipped and not events.get(k, {}).get("choice")), None)
        if key is None:
            self.page("That is the last card for now.")
            self.text("Skipped cards return when you start another round.")
            self.button("Back", self.home)
            return
        # A closed window can leave an unanswered forecast. Resume it unchanged.
        sealed = events[key]["forecast"] if key in events else forecast(self.path, key)
        _, subject, story = CARDS[key]
        self.page(subject)
        self.text(story, 14)
        self.text("Which would you do first?")

        def choose(action):
            request(self.path, "choose", key, action)
            self.page("You chose to " + action)
            self.explain(sealed)
            self.button("Next dilemma", lambda: self.next_card(skipped))
            self.button("Back", self.home)

        def skip():
            request(self.path, "forget", key)
            self.next_card(skipped | {key})

        for label in ACTIONS:
            self.button(MOVES[label], lambda a=label: choose(a))
        self.button("Something else / skip", skip)
        self.button("Back", self.home)

    def explain(self, info):
        if info and info["suggestion"]:
            self.text("My guess was to " + info["suggestion"] + ".")
            self.text("Another option was to " + info["alternative"] + ".")
        elif info:
            self.text("I held back. " + info["reason"] + ".")
        if info:
            self.text("Earlier choices in this group: " + ", ".join(
                f"{a} {n}" for a, n in info["support"].items()))

    def consult(self, by_subject=False):
        self.page("Which subject?" if by_subject else "Which situation fits?")
        groups = {v[1]: v[1] for v in CARDS.values()} if by_subject else SITUATIONS
        def show(context):
            data = request(self.path, "inspect")
            if not data["enabled"]:
                return self.home()
            self.page(groups[context])
            info = advice(data["events"], context, by_subject=by_subject)
            if info["suggestion"]:
                self.text(MOVES[info["suggestion"]], 14)
            self.explain(info)
            self.text("A suggestion only. This visit teaches me nothing.")
            self.button("Back", self.home)
        for key, title in groups.items():
            self.button(title, lambda k=key: show(k))
        self.button("Back", self.home)

    def review(self, index):
        data = request(self.path, "inspect")
        events = data["events"]
        if not events:
            return self.home()
        row = events[index % len(events)]
        key = row["id"]
        self.page(f"Review   {index % len(events)+1} / {len(events)}")
        self.text(CARDS[key][2])
        self.text("Your choice: " + (row["choice"] or "unanswered"))
        if row["choice"] and data["enabled"]:
            self.explain(row["forecast"])
            for label in ACTIONS:
                if label != row["choice"]:
                    self.button("Change to " + label, lambda a=label: self.change("correct", key, a))
        self.button("Forget this card", lambda: self.change("forget", key))
        self.button("Next card", lambda: self.review(index+1))
        self.button("Back", self.home)


if __name__ == "__main__":
    window = tk.Tk()
    Practice(window, local_path().with_name("practice-v1.sqlite3"))
    window.mainloop()
