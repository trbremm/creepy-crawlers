const samples = [
  {
    "shelf": {
      "types": {
        "sign": [
          "-1",
          "0",
          "1"
        ],
        "flag": [
          "off",
          "on"
        ]
      },
      "inputs": {
        "x": "sign",
        "y": "sign"
      },
      "goal": "sign",
      "parts": [
        {
          "id": "neg",
          "args": [
            "sign"
          ],
          "out": "sign",
          "note": "Reverse the sign",
          "table": [
            "1",
            "0",
            "-1"
          ]
        },
        {
          "id": "times",
          "args": [
            "sign",
            "sign"
          ],
          "out": "sign",
          "note": "Multiply signs",
          "table": [
            "1",
            "0",
            "-1",
            "0",
            "0",
            "0",
            "-1",
            "0",
            "1"
          ]
        },
        {
          "id": "choose",
          "args": [
            "flag",
            "sign",
            "sign"
          ],
          "out": "sign",
          "note": "If flag on take first sign, else second",
          "table": [
            "-1",
            "0",
            "1",
            "-1",
            "0",
            "1",
            "-1",
            "0",
            "1",
            "-1",
            "-1",
            "-1",
            "0",
            "0",
            "0",
            "1",
            "1",
            "1"
          ]
        },
        {
          "id": "lit",
          "args": [
            "sign"
          ],
          "out": "flag",
          "note": "On for either nonzero sign",
          "table": [
            "on",
            "off",
            "on"
          ]
        },
        {
          "id": "hold",
          "args": [
            "flag",
            "flag"
          ],
          "out": "flag",
          "states": 2,
          "note": "Set then reset flags. Reset wins. Initially off.",
          "table": [
            [
              "off",
              0
            ],
            [
              "off",
              0
            ],
            [
              "on",
              1
            ],
            [
              "off",
              0
            ],
            [
              "on",
              1
            ],
            [
              "off",
              0
            ],
            [
              "on",
              1
            ],
            [
              "off",
              0
            ]
          ]
        }
      ]
    },
    "tree": [
      "choose",
      [
        "hold",
        [
          "lit",
          "y"
        ],
        [
          "lit",
          [
            "times",
            "x",
            "y"
          ]
        ]
      ],
      [
        "neg",
        "x"
      ],
      "x"
    ],
    "frame": {
      "x": "1",
      "y": "0"
    }
  },
  {
    "shelf": {
      "types": {
        "words": [
          "hunt",
          "stop",
          "seek",
          "turn"
        ],
        "hunger": [
          "000",
          "100",
          "010",
          "001"
        ],
        "link": [
          "quiet",
          "B-L",
          "L-M",
          "M-B"
        ],
        "path": [
          "no",
          "yes"
        ]
      },
      "inputs": {
        "first": "words",
        "second": "words",
        "needs": "hunger"
      },
      "goal": "path",
      "parts": [
        {
          "id": "hear",
          "args": [
            "words",
            "hunger"
          ],
          "out": "link",
          "note": "Active follower-target pair or quiet. Hunger bits in beetle, light, moth order. {'hunt': 'The beetle follows the light unless it is hungry.', 'stop': 'The beetle no longer follows the light.', 'seek': 'The moth is followed by the light.', 'turn': 'The moth follows the beetle.'}",
          "table": [
            "B-L",
            "quiet",
            "B-L",
            "B-L",
            "quiet",
            "quiet",
            "quiet",
            "quiet",
            "L-M",
            "L-M",
            "L-M",
            "L-M",
            "M-B",
            "M-B",
            "M-B",
            "M-B"
          ]
        },
        {
          "id": "path",
          "args": [
            "link",
            "link"
          ],
          "out": "path",
          "note": "Yes if first active target is second active follower",
          "table": [
            "no",
            "no",
            "no",
            "no",
            "no",
            "no",
            "yes",
            "no",
            "no",
            "no",
            "no",
            "yes",
            "no",
            "yes",
            "no",
            "no"
          ]
        }
      ]
    },
    "tree": [
      "path",
      [
        "hear",
        "first",
        "needs"
      ],
      [
        "hear",
        "second",
        "needs"
      ]
    ],
    "frame": {
      "first": "hunt",
      "second": "seek",
      "needs": "000"
    }
  },
  {
    "shelf": {
      "types": {
        "World": [
          "000",
          "001",
          "010",
          "011",
          "100",
          "101",
          "110",
          "111"
        ],
        "Question": [
          "A",
          "B",
          "C",
          "AB",
          "AC",
          "BC"
        ],
        "Bit": [
          "0",
          "1"
        ]
      },
      "inputs": {
        "world": "World",
        "question": "Question"
      },
      "goal": "Bit",
      "parts": [
        {
          "id": "first",
          "args": [
            "World",
            "Question"
          ],
          "out": "Bit",
          "note": "Read the first named register.",
          "table": [
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "1",
            "0",
            "0",
            "0",
            "0",
            "1",
            "0",
            "0",
            "0",
            "1",
            "0",
            "1",
            "1",
            "0",
            "0",
            "1",
            "1",
            "0",
            "0",
            "1",
            "1",
            "0",
            "1",
            "0",
            "1",
            "1",
            "1",
            "0",
            "1",
            "1",
            "0",
            "1",
            "1",
            "1",
            "1",
            "1",
            "1",
            "1",
            "1",
            "1"
          ]
        },
        {
          "id": "second",
          "args": [
            "World",
            "Question"
          ],
          "out": "Bit",
          "note": "Read the second register or return zero.",
          "table": [
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "1",
            "1",
            "0",
            "0",
            "0",
            "1",
            "0",
            "0",
            "0",
            "0",
            "0",
            "1",
            "1",
            "1",
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "0",
            "1",
            "1",
            "0",
            "0",
            "0",
            "1",
            "0",
            "0",
            "0",
            "0",
            "0",
            "1",
            "1",
            "1"
          ]
        },
        {
          "id": "parity",
          "args": [
            "Bit",
            "Bit"
          ],
          "out": "Bit",
          "note": "Return one when the two bits differ.",
          "table": [
            "0",
            "1",
            "1",
            "0"
          ]
        }
      ]
    },
    "tree": [
      "parity",
      [
        "first",
        "world",
        "question"
      ],
      [
        "second",
        "world",
        "question"
      ]
    ],
    "frame": {
      "world": "010",
      "question": "AB"
    }
  },
  {
    "shelf": {
      "types": {
        "bit": [
          "0",
          "1"
        ]
      },
      "inputs": {
        "pin": "bit"
      },
      "goal": "bit",
      "parts": [
        {
          "id": "I",
          "args": [
            "bit"
          ],
          "out": "bit",
          "table": [
            "0",
            "1"
          ],
          "note": "0 goes to 0, 1 goes to 1"
        },
        {
          "id": "X",
          "args": [
            "bit"
          ],
          "out": "bit",
          "table": [
            "1",
            "0"
          ],
          "note": "0 goes to 1, 1 goes to 0"
        },
        {
          "id": "Z",
          "args": [
            "bit"
          ],
          "out": "bit",
          "table": [
            "0",
            "0"
          ],
          "note": "0 goes to 0, 1 goes to 0"
        },
        {
          "id": "H",
          "args": [
            "bit"
          ],
          "out": "bit",
          "table": [
            "1",
            "1"
          ],
          "note": "0 goes to 1, 1 goes to 1"
        }
      ]
    },
    "tree": [
      "*",
      2,
      "X",
      "pin"
    ],
    "frame": {
      "pin": "0"
    }
  }
]
