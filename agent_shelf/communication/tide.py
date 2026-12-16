"""Twelve islands. Only the crew's correspondence crosses between watches."""

import argparse
import json
import random
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .growth import END, ENV, Slot, emit, fingerprint, local_server, user

ISLES = "Sedge Flint Lark Willow Ash Glass Orchard Bell Salt Pearl Cloud Ember".split()
KEEPERS = "Ada Mo Tan Ivo Kit Lea Ren Nia Una Jan Lu Bo".split()
PLACES = ["Quay", "Ropewalk", "Beacon", "Market", "Hall", "School", "Orchard", "Infirmary", "Reef"]
SIGHTS = [
    "A ferry knocks against its mooring.",
    "Hemp hangs in long wet braids.",
    "A lantern as tall as a man swings in the wind.",
    "Stalls float on barrels.",
    "A line of soaked families waits inside.",
    "Chalk marks show where the water rose.",
    "Pears bob between the trees.",
    "The cots stand on bricks.",
    "A stranded skiff scrapes the rocks.",
]
CREW = ["Mira, a ferry pilot", "Orin, a village nurse", "Fen, a lamp maker"]
REQUEST = "Ada's letter: The flood cut off twelve islands. Please get families under cover and relight the beacons so the night ferries can run. Decide what comes first."
DIRECTIONS = [(-3, "north"), (3, "south"), (-1, "west"), (1, "east")]


@dataclass
class Coast:
    island: int = 0
    place: int = 0
    coins: int = 5
    food: int = 2
    oil: int = 1
    rope: int = 0
    craft: int = 0
    care: int = 0
    trust: int = 0
    done: list = field(default_factory=list)
    seen: list = field(default_factory=list)
    event: str = REQUEST

    def name(self, i):
        return ISLES[self.island] + " " + PLACES[i]

    def options(self):
        p = self.place
        k = KEEPERS[self.island]
        actions = {}

        def offer(tag, label, effect, **changes):
            key = f"{self.island}/{tag}"
            if key not in self.done and all(getattr(self, a) + v >= 0 for a, v in changes.items()):
                actions[label] = (key, effect, changes)

        if p == 0:
            offer("work", "Unload the mail for 3 coins", "The postmaster pays you.", coins=3)
            for d in (-1, 1):
                dest = (self.island + d) % 12
                fare = 0 if self.trust >= 3 or f"{self.island}/light" in self.done else 1
                if self.coins >= fare:
                    actions[f"Ferry to {ISLES[dest]} for {fare} coins"] = (
                        None,
                        "You cross the channel.",
                        dict(island=dest - self.island, coins=-fare),
                    )
        if p == 1:
            offer(
                "rope",
                "Braid a rescue line with " + k,
                "You learn a splice and keep the rope.",
                rope=1,
                craft=1,
            )
        if p == 2:
            offer(
                "light",
                "Relight the beacon with one oil flask",
                "The night ferry sounds its horn. Passage out is free.",
                oil=-1,
                trust=1,
            )
            if self.craft >= 2 and not self.oil:
                offer(
                    "light",
                    "Rebuild the solar mirror to light the beacon",
                    "The mirror catches the sun. Passage out is free.",
                    trust=1,
                )
        if p == 3:
            offer(
                "oil",
                "Buy two oil flasks for 2 coins",
                "The merchant packs two flasks.",
                coins=-2,
                oil=2,
            )
            offer(
                "meal",
                "Buy three meals for 2 coins",
                "You receive three hot meals.",
                coins=-2,
                food=3,
            )
        if p == 4:
            offer(
                "shelter",
                "Feed and shelter the waiting families for one meal",
                k + " opens the loft. Families sleep under a dry roof.",
                food=-1,
                trust=1,
            )
            offer(
                "charter",
                "Read the ferrymen's charter",
                "Three acts of service earn free passage across every channel.",
            )
        if p == 5:
            offer(
                "teach",
                "Help " + k + " teach first aid",
                "Children practise bandaging. You learn too.",
                care=1,
                trust=1,
            )
            offer(
                "map",
                "Read the keeper's notebook",
                "Two lessons in splicing let you rebuild a beacon mirror without oil.",
            )
        if p == 6:
            offer(
                "fruit", "Gather pears for two meals", "Your coat pockets bulge with pears.", food=2
            )
        if p == 7:
            if self.care:
                offer(
                    "heal",
                    "Tend the injured with your first aid training",
                    "The patients can travel again.",
                    trust=1,
                    coins=2,
                )
            else:
                offer(
                    "heal",
                    "Give a meal to the injured",
                    "A nurse shows you how to dress a wound.",
                    food=-1,
                    care=1,
                    trust=1,
                )
        if p == 8:
            offer(
                "rescue",
                "Pull the stranded crew ashore using a rope",
                "The rescued crew gives you oil and two coins.",
                rope=-1,
                trust=1,
                oil=1,
                coins=2,
            )
        for delta, direction in DIRECTIONS:
            i = p + delta
            if 0 <= i < 9 and (abs(delta) == 3 or i // 3 == p // 3):
                label = self.name(i)
                actions[
                    f"Go {direction} to {label}" + (" (visited)" if label in self.seen else "")
                ] = (None, "You arrive at " + label + ".", dict(place=delta))
        return actions

    def observe(self, t):
        name = self.name(self.place)
        if name not in self.seen:
            self.seen.append(name)
        items = list(self.options())
        random.Random(681 + t).shuffle(items)
        facts = ", ".join(
            f"{a} {getattr(self, a)}"
            for a in ("coins", "food", "rope", "oil", "craft", "care", "trust")
        )
        local = ", ".join(
            key.split("/")[1] for key in self.done if key.startswith(f"{self.island}/")
        )
        scene = f"{self.event}\n{name}. {SIGHTS[self.place]} {KEEPERS[self.island]} is the local keeper.\n{facts}. Local work completed: {local or 'none'}.\n"
        scene += "\n".join(f"{i + 1} {v}" for i, v in enumerate(items))
        return scene + "\nSend only the number of your next instruction.", items

    def act(self, label):
        key, self.event, changes = self.options()[label]
        if key:
            self.done.append(key)
        for a, v in changes.items():
            setattr(self, a, getattr(self, a) + v)


def run(out, steps):
    out.mkdir(parents=True, exist_ok=False)
    coast = Coast()
    notes = [""] * 3
    note = ""
    emit(
        out / "setup.json",
        dict(steps=steps, model=fingerprint(ENV / "models/qwen.gguf"), crew=CREW),
    )
    with local_server(out) as server, (out / "log.jsonl").open("x", encoding="utf-8") as log:
        slot = Slot(*server)

        def ask(prompt, limit, grammar=None):
            params = dict(
                prompt=prompt,
                n_predict=limit,
                temperature=0,
                seed=1,
                cache_prompt=True,
                id_slot=0,
                stop=["<|im_end|>"],
            )
            if grammar:
                params["grammar"] = grammar
            r = slot.post("/completion", **params)
            if r.get("truncated"):
                raise RuntimeError("history truncated")
            reply = r["content"].strip()
            print(
                json.dumps(
                    dict(t=t, who=who, params=params, reply=reply, cache=r["timings"]["cache_n"])
                ),
                file=log,
                flush=True,
            )
            return reply

        for t in range(steps):
            who = t // 4 % 3
            if t % 4 == 0:
                role = f"You are {CREW[who]} on relief duty. You share supplies and travel together. {REQUEST} Inland paths form three rows from north to south: Quay, Ropewalk, Beacon / Market, Hall, School / Orchard, Infirmary, Reef."
                prompt = (
                    f"<|im_start|>system\n{role}\nYour last note: {notes[who]}\nIncoming dispatch: {note}"
                    + END
                )
            scene, items = coast.observe(t)
            prompt += user(scene)
            answer = ask(prompt, 1, "root ::= [1-" + str(len(items)) + "]")
            label = items[int(answer) - 1]
            coast.act(label)
            print(t + 1, who, label, flush=True)
            prompt += answer + END
            if t % 4 == 3:
                note = ask(
                    prompt
                    + user(
                        coast.event
                        + " Write a single brief practical dispatch for the next watch. Mention unfinished work."
                    ),
                    36,
                )
                print(">", note, flush=True)
                notes[who] = note
            emit(out / "state.json", dict(step=t + 1, world=asdict(coast), notes=notes))


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--steps", type=int, default=72)
    args = p.parse_args()
    run(args.out, args.steps)
