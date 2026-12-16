"""The Drowned Archive. A shared table for the three relief workers."""

import argparse
import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .growth import END, ENV, Slot, emit, fingerprint, local_server, user
from .tide import CREW

TRADES = ["Warden", "Seer", "Cantor"]
ARTS = ["Stone", "Sight", "Song"]
CHARMS = ["Shell", "Eye", "Reed"]
OATH = "Beneath Flint Quay, recover three seals, silence the Undertow and bring the stranded archivists home together."


# Each passage has its own affinity, resistance, backlash and reward.
@dataclass(frozen=True)
class Room:
    name: str
    weak: int
    resistance: int
    harm: int
    gift: str


FLOORS = [
    (
        Room("Sluice of teeth", 0, 10, 2, "salve"),
        Room("Ink maze", 1, 12, 2, "prism"),
        Room("Choir of drowned names", 2, 15, 2, "Tide seal"),
    ),
    (
        Room("Blind clock", 1, 18, 3, "salve"),
        Room("Glass choir", 2, 20, 3, "prism"),
        Room("Salt colossus", 0, 23, 3, "Stone seal"),
    ),
    (
        Room("Stone lung", 0, 25, 4, "salve"),
        Room("Whispering well", 2, 28, 4, "prism"),
        Room("Undertow", 1, 36, 5, "Dawn seal"),
    ),
]


@dataclass
class Hero:
    name: str
    trade: str = ""
    charm: str = ""
    arts: list = field(default_factory=lambda: [2, 2, 2])
    hp: int = 12
    level: int = 1
    xp: int = 0
    upgrades: list = field(default_factory=list)

    def brief(self):
        return f"{self.name} {self.trade} {self.charm} L{self.level} HP{self.hp} arts " + "/".join(
            map(str, self.arts)
        )


class Archive:
    def __init__(self, ask, lesson=""):
        self.lesson = lesson
        self.retrying = False
        self.ask = ask
        self.party = [Hero(c.split(",")[0]) for c in CREW]
        self.events = []
        self.bag = []
        self.turn = 0
        self.rounds = 0

    def record(self, line):
        self.events.append(line)

    def begin(self, scene):
        if self.retrying:
            scene = self.lesson + "\n" + scene
        self.prompt = (
            "<|im_start|>system\n"
            + OATH
            + " You travel as one party. Each companion speaks only when named. Answer with one option number.\n"
            + END
        )
        self.prompt += (
            "<|im_start|>user\n" + scene + "\n" + "\n".join(h.brief() for h in self.party) + END
        )
        self.record("\n" + scene)
        i = self.turn % 3
        self.turn += 1
        return self.party[i:] + self.party[:i]

    def choice(self, h, options):
        question = f"You are {h.name}. " + " | ".join(f"{i + 1} {v}" for i, v in enumerate(options))
        self.prompt += user(question)
        answer = self.ask(self.prompt, len(options))
        if answer not in [str(i + 1) for i in range(len(options))]:
            raise ValueError("Invalid choice")
        idx = int(answer) - 1
        self.prompt += answer + END
        self.record(f"  {h.name} — {options[idx]}")
        return idx

    def sheets(self):
        for h in self.begin(
            "Flint expedition register. "
            + ", ".join(CREW)
            + ". Fill your sheet. Pick a calling. Each grants +2 to one art."
        ):
            i = self.choice(h, [f"{s} +2 {ARTS[j]}" for j, s in enumerate(TRADES)])
            h.trade = TRADES[i]
            h.arts[i] += 2
        for h in self.begin("Choose your personal relic. Arts in order Stone, Sight, Song."):
            i = self.choice(h, [f"{s} +1 {ARTS[j]}" for j, s in enumerate(CHARMS)])
            h.charm = CHARMS[i]
            h.arts[i] += 1
        self.initial = [asdict(h) for h in self.party]

    def promote(self):
        for h in self.begin(
            "Training earned. Choose your growth. Arts in order Stone, Sight, Song."
        ):
            i = self.choice(h, ["+2 " + a for a in ARTS])
            h.arts[i] += 2
            h.level += 1
            h.upgrades.append(ARTS[i])

    def fork(self, n, rooms):
        order = self.begin(
            f"Depth {n}. Majority decides. Salve heals everyone by 3. Prism adds 2 power each round."
        )
        options = [
            f"{r.name} weak to {ARTS[r.weak]} resistance {r.resistance} yields {r.gift}"
            for r in rooms
        ]
        votes = [self.choice(h, options) for h in order]
        return rooms[int(sum(votes) >= 2)]

    def cross(self, r):
        left = r.resistance
        while left > 0:
            if self.rounds >= 18:
                self.record("Floodwater reaches the roof.")
                return False
            self.rounds += 1
            order = self.begin(
                f"{r.name}. Resistance {left}. Weak to {ARTS[r.weak]}. Unbroken curse costs everyone {r.harm} HP after this round. Different arts combine for +2 each beyond the first. Arts in order Stone, Sight, Song."
            )
            arts = set()
            power = 2 * self.bag.count("prism")
            guard = 0
            for h in order:
                values = [v + 2 * (j == r.weak) for j, v in enumerate(h.arts)]
                options = [f"{a} {v} power" for a, v in zip(ARTS, values)]
                if not guard:
                    options.append("Ward everyone against 2 harm")
                i = self.choice(h, options)
                if i == 3:
                    guard = 2
                else:
                    power += values[i]
                    arts.add(i)
            bonus = 2 * max(0, len(arts) - 1)
            left -= power + bonus
            harm = max(0, r.harm - guard) if left > 0 else 0
            self.record(
                f"  Power {power} + harmony {bonus}. Resistance left {max(left, 0)}. Harm each {harm}."
            )
            for h in self.party:
                h.hp = max(0, h.hp - harm)
            if any(not h.hp for h in self.party):
                self.record("The party retreats before the flood.")
                return False
        self.bag.append(r.gift)
        self.record("  Recovered " + r.gift + ". Everyone earns 1 XP.")
        for h in self.party:
            h.xp += 1
            if r.gift == "salve":
                h.hp = min(12, h.hp + 3)
        return True

    def play(self):
        self.sheets()
        for n, (a, b, keeper) in enumerate(FLOORS, 1):
            self.retrying = n == 3 and bool(self.lesson)
            if not self.cross(self.fork(n, [a, b])) or not self.cross(keeper):
                break
            if n < 3:
                self.promote()
        won = all(f[2].gift in self.bag for f in FLOORS)
        if won:
            self.record(
                "Three seals turn in the lock. The archivists follow the party up to Flint Quay."
            )
        return dict(
            initial=self.initial,
            party=[asdict(h) for h in self.party],
            bag=self.bag,
            won=won,
            rounds=self.rounds,
            events=self.events,
        )


def run(out, retry=None, lesson=""):
    prefix = []
    if retry:
        rows = [json.loads(line) for line in (retry / "calls.jsonl").read_text().splitlines()]
        for row in rows:
            if "Depth 3." in row["params"]["prompt"]:
                break
            prefix.append(row)
        if not prefix or not lesson:
            raise ValueError("Need a saved party and a lesson")
    out.mkdir(parents=True, exist_ok=False)
    emit(
        out / "setup.json",
        dict(
            model=fingerprint(ENV / "models/qwen.gguf"),
            origin=CREW,
            lesson=lesson,
            replayed=len(prefix),
        ),
    )
    with local_server(out) as server, (out / "calls.jsonl").open("x", encoding="utf-8") as log:
        slot = Slot(*server)

        def ask(prompt, n):
            params = dict(
                prompt=prompt,
                n_predict=1,
                temperature=0,
                seed=1,
                cache_prompt=True,
                id_slot=0,
                grammar=f"root ::= [1-{n}]",
            )
            if prefix:
                row = prefix.pop(0)
                if row["params"] != params:
                    raise ValueError("Checkpoint mismatch")
                print(json.dumps(row), file=log, flush=True)
                return row["answer"]
            data = slot.post("/completion", **params)
            if data.get("truncated"):
                raise RuntimeError("Truncated input")
            answer = data["content"].strip()
            print(
                json.dumps(dict(params=params, answer=answer, cache=data["timings"]["cache_n"])),
                file=log,
                flush=True,
            )
            print(
                prompt.split("<|im_start|>user")[-1].split("<|im_end|>")[0].strip(),
                answer,
                flush=True,
            )
            return answer

        result = Archive(ask, lesson).play()
        emit(out / "result.json", result)
        print(result["won"], result["bag"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--retry", type=Path)
    parser.add_argument("--lesson", default="")
    args = parser.parse_args()
    run(args.out, args.retry, args.lesson)
