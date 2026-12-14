"""Project SteamPunk. Prepare a read-only catalog once for a chat session."""


class SearchIndex:
    def __init__(self, entries):
        self.rows = []
        self.by_kind = {}
        for entry in entries.values():
            row = (entry, (entry.name + " " + entry.description).lower())
            self.rows.append(row)
            self.by_kind.setdefault(entry.kind, []).append(row)

    def matches(self, words, kind):
        rows = self.by_kind.get(kind, ()) if kind else self.rows
        if not words:
            return (entry for entry, _ in rows)
        first, *rest = words
        return (entry for entry, text in rows
                if first in text and (not rest or all(word in text for word in rest)))
