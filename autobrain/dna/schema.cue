// The words of this schema are registered in genome/words.json, which is the authority (genome/SPEC.md).
// `python genome/check.py` judges every card in CI without cue; this file is the same core as CUE types, kept for
// writers who have cue. A word is added there first, then here.
// The compiler's DNA: a body card (autobrain/bodies/*.body.json) as a typed schema.
// Owner 2026-12-13: a small model will sit "between human and compiler entrance" and write this,
// never parts. `cue vet -d '#Body' schema.cue <card>.json` is the judge of every card it writes.
// Each constraint names the designer rule (autobrain/design.py) that would otherwise fail late or silently.
package dna

import "list"

#Code: "ring" | "pair" | "dip" | "arrow"
#Range: [number, number]

#Port: {
	code:  #Code
	size:  int & >=1
	range: #Range
	range: [_, >range[0]]              // a range must be increasing
	sign:  string & !=""               // what + means, in words (L110: every port says its sign)
	at?:   string
	...
	if code == "pair" {size: 2}        // a mirror pair is two senses (design G1b)
	if code == "dip" {size: 1}
	if code == "arrow" {size: 2}
	if code == "ring" {size: >=3}
}

#Need: {
	what:      string
	sensed_by: string
	approach:  bool
	arousal?:  "while sensed"
	// trial words (genome/words.json, admitted 2026-12-14): read by autobrain/gaits.py
	arrive?:   string                  // the sense that fires when the need is met (checked below)
	economy?:  bool                    // a cost to keep low; selects the gait choice
}

#Body: {
	format:      "body-card"
	version:     1
	name:        =~"^[a-z][a-z0-9_]*$"
	sentence:    string & !=""
	tick_ms:     int & >0
	written_by?: string
	source?:     string
	body: {
		segments:          int & >=1
		head:              "front"
		mirror:            "left-right" | "none"
		locomotion:        "undulate" | "walk"
		legs_per_segment?: int & >=1
		gaits?: [...string]                                     // trial word (genome/words.json): ways the body can move
		if locomotion == "walk" {legs_per_segment: int & >=1}   // design G5b: one step line per leg
	}
	senses: [string]:  #Port
	actions: [string]: #Port
	needs: [...#Need] & [_, ...]                            // at least one need, or no want gets written
	needs: [...{sensed_by: or([for k, _ in senses {k}])}]  // a need is sensed by a sense the body has
	needs: [...{arrive?: or([for k, _ in senses {k}])}]    // ... and its arrival is a sense too, not a sentence
	numbers: {
		note?:      string
		beat_ticks: int & >=4
		beat_ticks: 2 * div(beat_ticks, 2)                  // design P1: a ring beats with period 2(n+1), so even
		steer_max:  number & >0
		...
	}
	// design G5 (the fish's mix rule) reads these: an undulating body must give them
	if body.locomotion == "undulate" {numbers: {wave_amp: number & >0, steer_gain: number & >0}}
	// design G2: a need that arouses while sensed sets a vigour level from a seen-food threshold
	for n in needs if n.arousal != _|_ {
		numbers: {vigour: {full: number, cruise: number & <full, max: number & >=full}, food_seen_level: number & >0 & <1}
	}
	// a walking body moves every leg: the action that sits at the legs has one entry per leg (invariant I2).
	// Other actions (the pillbug's curl and drive) are free: the 12-13 rule sized every action as a leg ring.
	if body.locomotion == "walk" {
		for k, a in actions if a.at != _|_ if a.at == "legs" {
			actions: (k): size: body.segments * body.legs_per_segment
		}
		_legs: [for k, a in actions if a.at != _|_ if a.at == "legs" {k}]
		_legs: [_, ...]
	}
}

// The pulse genome of #46 genome-fold (volumes/genome.py gene()): the recipe a request compiles to before growth.
// `cue vet -d '#Genome' schema.cue genome.json`. Each limit is one the grower would hit later.
#Genome: {
	version: 1
	target:  int & >=4 & <=16              // gene(): 4 to 16 ticks
	target:  2 * div(target, 2)             // every lattice edge changes checkerboard colour: an odd ring cannot close
	bud:     [1, 0] | [0, 1] | [-1, 0] | [0, -1]   // one lattice step
	turns:   [...(1 | -1)] & [_, ...]       // quarter turns the fold may use
	hinges:  int & >=1
	signs:   [...(1 | -1)] & [_, ...]       // +1 plain ring (beat = cells), -1 seam + detector (beat = 2 x cells)
	budget:  int & >=4 & <=64
	// the smallest ring that can beat `target` must fit: target/2 cells with a seam, target cells without
	if list.Contains(signs, -1) {budget: >=div(target, 2)}
	if !list.Contains(signs, -1) {budget: >=target}
}

// The vernier gene (vernier/README.md proposal 1, PR 337): a beat as two coprime ring sizes (pitches, grown) plus
// where the spark re-enters (entries, contacts that may move while running). Its meaning is one line of arithmetic:
// the beat is the number in 1..p*q whose remainders are the entries (0 and 0 mean p*q), so a front door's gene can be
// checked by round trip. CUE checks the arithmetic; coprimality is checked for the small pitches the toys use.
#VernierGene: {
	version: 1
	beat:    int & >=1
	pitches: [int & >=2, int & >=2]
	entries: [int & >=0 & <pitches[0], int & >=0 & <pitches[1]]
	beat:    <=(pitches[0] * pitches[1])
	entries: [mod(beat, pitches[0]), mod(beat, pitches[1])]
	_shared: [for d in list.Range(2, 17, 1) if mod(pitches[0], d) == 0 && mod(pitches[1], d) == 0 {d}]
	_shared: []                                // no common factor (checked up to 16)
}
