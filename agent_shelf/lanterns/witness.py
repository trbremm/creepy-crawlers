"""Run with no arguments to collect, or with a draft directory to replay."""
from itertools import permutations
import sys
from select_parts import MENU, HERE, submit, datetime


def probe(folder, live):
    def ask(name, system, prompt, limit):
        if live:
            return submit(folder, name, system, prompt, limit)
        return (folder / (name + ".txt")).read_text(encoding="utf-8")

    original, items = MENU["labels"]
    for task, goal, target in [
        ("labels", original, (1, 3)),
        ("fresh", original.replace("One space", "Two spaces").replace("three", "one"), (2, 1)),
    ]:
        choices = dict(zip(items + ["'  ' + ' '.join(line2)"], [(1, 3), (2, 3), (0, 1), (2, 1)]))
        if task == "fresh":
            del choices[items[0]]
        else:
            del choices["'  ' + ' '.join(line2)"]
        sample = ask(task, "Output only the resulting line with each space replaced by a dot.",
                     goal + " line2 = ['1', '2', '3', '4']", 32)
        matches = [pair for pair in choices.values() if
                   "." * pair[0] + ("." * pair[1]).join("1234") == sample]
        print(task, repr(sample), "mechanical match", matches, "expected", target)
        for arm, extra in [("plain", ""), ("example", "\nExample for digits 1 through 4 (dots represent spaces): " + sample)]:
            scores, leading = [], []
            for i, order in enumerate(permutations(choices)):
                prompt = goal + extra + "\n" + "\n".join(f"{letter}. {item}" for letter, item in zip("ABC", order))
                answer = ask(f"{task}-{arm}-{i}", "Pick the correct Python expression. Output only A, B or C.", prompt, 12)
                key = dict(zip("ABC", map(choices.get, order)))
                scores.append(key.get(answer) == target)
                leading.append(key.get(answer[:1]) == target)
            print(task, arm, "strict", sum(scores), scores, "leading", sum(leading), leading)


if __name__ == "__main__":
    live = len(sys.argv) == 1
    folder = HERE / "drafts" / (datetime.now().strftime("%Y%m%d-%H%M%S") if live else sys.argv[1])
    if live:
        folder.mkdir()
    print(folder)
    probe(folder, live)
