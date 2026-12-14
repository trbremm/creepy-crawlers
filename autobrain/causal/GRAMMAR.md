# Two words for the genome: `moved_by` and `keep`

A body card (`autobrain/bodies/<name>.body.json`) lists senses, actions and needs. This note adds two words
to it, and one optional word for order. An **overlay** file holds only the additions for one creature, so the
truthful card stays as its reader wrote it.

The idea in one line: **the card says what moves what in the body; the brain is that chain read backwards.**

## `moved_by` (a fact about the body)

A sense changes because something else changes. `moved_by` names that something: another sense, or an action.
It is a fact about the body and its physics. It says nothing about any brain.

    "moved_by": {
      "<sense>": [ {"by": "<a sense or an action on the card>",
                    "part": "all" | "x" | "y",              (optional: which part of THIS sense is moved; default all)
                    "through": "all" | "sum" | "difference"  (optional: which part of the MOVER does it; default all)
                  }, ... ]
    }

Rules for writing it:

- Write the **nearest** cause. If a rudder turns the boat, and turning swings the bearing of a buoy in the eye,
  write `yaw_rate` moved by `rudder` and `eye` moved by `yaw_rate`. Do not also write `eye` moved by `rudder`.
- Only use names that are senses or actions on the card. If the true cause has no sense and no action on the
  card, leave the link out and say so under `cannot_say`.
- A sense that is the rate of another (a speed for a position, a turn rate for an angle) moves it: the angle is
  `moved_by` its rate.
- `part` is for a sense with two parts (an arrow has x and y; a ring or pair that reports a direction has
  "x" = ahead/behind and "y" = left/right or up/down, whichever its second axis is).
- `through` is for a mover that is a pair doing two jobs: both together (`sum`) or one against the other
  (`difference`).

Example, a boat (not in the repository):

    "moved_by": {
      "eye":      [{"by": "yaw_rate", "part": "y"}, {"by": "speed", "part": "x"}],
      "yaw_rate": [{"by": "rudder"}],
      "speed":    [{"by": "screws", "through": "sum"}]
    }

## `keep` (a need that is a state)

The card's old need says `approach: true/false`: there is a thing elsewhere, go to it or away. Many needs are
instead a value of the body's own state to hold: a depth, a level, a spacing, a speed, a stored amount.

    {"what": "<plain name>", "keep": "<sense>", "at": <target>}

`at` is one of: a number; `[x, y]` for an arrow sense; the name of a sense on the card (track that sense);
or `{"need": "<what of another need>"}` (hold whatever that other need asks for).

Examples: `{"what": "depth", "keep": "depth", "at": 2.0}`, `{"what": "told speed", "keep": "speed", "at": "speed_cmd"}`.

An old-style need stays as it is: `{"what": "buoy", "sensed_by": "eye", "approach": true}`.

## `after` and `done_when` (order, optional)

    {"what": "load", "keep": "spring", "at": {"need": "measure"}, "after": "measure", "done_when": "<sense>"}

`after` names the need that must be done first. `done_when` names the sense on the card that says this need
is done (leave it out if no sense says so, and list that under `cannot_say`).

## The overlay file

    {
      "format": "body-card-overlay", "version": 1, "name": "<creature>", "written_by": "<who>",
      "moved_by": { ... },
      "needs": [ ... every need of the creature, old style or keep style, in the order they matter ... ],
      "cannot_say": [ {"what": "<a true thing about this body or its needs these words cannot say>"} ]
    }
