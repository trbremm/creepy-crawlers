const FRANKENSTEIN = {
 "version": 2,
 "shelves": {
  "computation": "Comparison, routing & decoding",
  "senses": "Senses & perception",
  "reflexes": "Reflexes & protection",
  "memory": "Memory & time",
  "drives": "Effort & internal state",
  "decisions": "Decisions & priorities",
  "navigation": "Navigation & steering",
  "motion": "Movement & coordination",
  "signals": "Signal processing & wiring",
  "unassigned": "Needs classification"
 },
 "made_of": {
  "volume": "Trained point-cloud volume: local links in space, runs at other densities and sizes",
  "compiled": "A frozen volume flattened to a tensor schedule: the same part, faster and portable",
  "tensor": "Plain tensor network with no spatial layout (dense, attention, small MLP)",
  "language model": "Frozen language model context",
  "geometry": "Demonstrated geometric operation with no weights (field port, seam, adapter)",
  "hand rule": "Handwritten code behind a port: a scaffold queued for replacement",
  "undeclared": "Not declared and not derivable: fix the metadata"
 },
 "parts": [
  {
   "id": "angle_avg3x_s1",
   "declared": "angle_avg3x_s1",
   "job": "angle",
   "label": "Encode steering as an angle",
   "shelf": "signals",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(steer, 0); right legs through a half turn"
    ],
    "outputs": [
     "unit arrow at angle arccos(g)"
    ]
   },
   "bar": "the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".06-.41 gain RMSE",
     "1": ".06-.10",
     "2": ".07-.11",
     "3": ".06-.12"
    },
    "seeds": "4 parts x 3 fresh clouds",
    "fix": "angle_field_s1-3 (12-12) hold 0.5x: .08-.16"
   },
   "metadata": "library/parts/angle_avg3x_s1.json",
   "weights": "library/parts/angle_avg3x_s1.pt"
  },
  {
   "id": "angle_avg3x_s2",
   "declared": "angle_avg3x_s2",
   "job": "angle",
   "label": "Encode steering as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(steer, 0); right legs through a half turn"
    ],
    "outputs": [
     "unit arrow at angle arccos(g)"
    ]
   },
   "bar": "the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/angle_avg3x_s2.json",
   "weights": "library/parts/angle_avg3x_s2.pt"
  },
  {
   "id": "angle_avg3x_s3",
   "declared": "angle_avg3x_s3",
   "job": "angle",
   "label": "Encode steering as an angle",
   "shelf": "signals",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(steer, 0); right legs through a half turn"
    ],
    "outputs": [
     "unit arrow at angle arccos(g)"
    ]
   },
   "bar": "the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".06-.41 gain RMSE",
     "1": ".06-.10",
     "2": ".07-.11",
     "3": ".06-.12"
    },
    "seeds": "4 parts x 3 fresh clouds",
    "fix": "angle_field_s1-3 (12-12) hold 0.5x: .08-.16"
   },
   "metadata": "library/parts/angle_avg3x_s3.json",
   "weights": "library/parts/angle_avg3x_s3.pt"
  },
  {
   "id": "angle_avg_s1",
   "declared": "angle_avg_s1",
   "job": "angle",
   "label": "Encode steering as an angle",
   "shelf": "signals",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(steer, 0); right legs through a half turn"
    ],
    "outputs": [
     "unit arrow at angle arccos(g)"
    ]
   },
   "bar": "the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".06-.41 gain RMSE",
     "1": ".06-.10",
     "2": ".07-.11",
     "3": ".06-.12"
    },
    "seeds": "4 parts x 3 fresh clouds",
    "fix": "angle_field_s1-3 (12-12) hold 0.5x: .08-.16"
   },
   "metadata": "library/parts/angle_avg_s1.json",
   "weights": "library/parts/angle_avg_s1.pt"
  },
  {
   "id": "angle_avg_s2",
   "declared": "angle_avg_s2",
   "job": "angle",
   "label": "Encode steering as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(steer, 0); right legs through a half turn"
    ],
    "outputs": [
     "unit arrow at angle arccos(g)"
    ]
   },
   "bar": "the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/angle_avg_s2.json",
   "weights": "library/parts/angle_avg_s2.pt"
  },
  {
   "id": "angle_avg_s3",
   "declared": "angle_avg_s3",
   "job": "angle",
   "label": "Encode steering as an angle",
   "shelf": "signals",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(steer, 0); right legs through a half turn"
    ],
    "outputs": [
     "unit arrow at angle arccos(g)"
    ]
   },
   "bar": "the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".06-.41 gain RMSE",
     "1": ".06-.10",
     "2": ".07-.11",
     "3": ".06-.12"
    },
    "seeds": "4 parts x 3 fresh clouds",
    "fix": "angle_field_s1-3 (12-12) hold 0.5x: .08-.16"
   },
   "metadata": "library/parts/angle_avg_s3.json",
   "weights": "library/parts/angle_avg_s3.pt"
  },
  {
   "id": "angle_field_s1",
   "declared": "angle_field_s1",
   "job": "angle",
   "label": "Encode steering as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(steer, 0); right legs through a half turn"
    ],
    "outputs": [
     "unit arrow at angle arccos(g)"
    ]
   },
   "bar": "the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".08-.16 gain RMSE (shelf averaged .06-.41)",
     "1": ".07-.10",
     "2": ".08-.10",
     "3": ".07-.10"
    },
    "seeds": "3 seeds x 3 fresh clouds (s2, s3 meet the .10 bar at 1x)"
   },
   "metadata": "library/parts/angle_field_s1.json",
   "weights": "library/parts/angle_field_s1.pt"
  },
  {
   "id": "angle_field_s2",
   "declared": "angle_field_s2",
   "job": "angle",
   "label": "Encode steering as an angle",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(steer, 0); right legs through a half turn"
    ],
    "outputs": [
     "unit arrow at angle arccos(g)"
    ]
   },
   "bar": "the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".08-.16 gain RMSE (shelf averaged .06-.41)",
     "1": ".07-.10",
     "2": ".08-.10",
     "3": ".07-.10"
    },
    "seeds": "3 seeds x 3 fresh clouds (s2, s3 meet the .10 bar at 1x)"
   },
   "metadata": "library/parts/angle_field_s2.json",
   "weights": "library/parts/angle_field_s2.pt"
  },
  {
   "id": "angle_field_s3",
   "declared": "angle_field_s3",
   "job": "angle",
   "label": "Encode steering as an angle",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(steer, 0); right legs through a half turn"
    ],
    "outputs": [
     "unit arrow at angle arccos(g)"
    ]
   },
   "bar": "the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".08-.16 gain RMSE (shelf averaged .06-.41)",
     "1": ".07-.10",
     "2": ".08-.10",
     "3": ".07-.10"
    },
    "seeds": "3 seeds x 3 fresh clouds (s2, s3 meet the .10 bar at 1x)"
   },
   "metadata": "library/parts/angle_field_s3.json",
   "weights": "library/parts/angle_field_s3.pt"
  },
  {
   "id": "angle_s1",
   "declared": "angle_s1",
   "job": "angle",
   "label": "Encode steering as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(steer, 0); right legs through a half turn"
    ],
    "outputs": [
     "unit arrow at angle arccos(g)"
    ]
   },
   "bar": "the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/angle_s1.json",
   "weights": "library/parts/angle_s1.pt"
  },
  {
   "id": "angle_s2",
   "declared": "angle_s2",
   "job": "angle",
   "label": "Encode steering as an angle",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(steer, 0); right legs through a half turn"
    ],
    "outputs": [
     "unit arrow at angle arccos(g)"
    ]
   },
   "bar": "the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "1x-only",
    "results": {
     "0.5": ".24-.70",
     "1": ".05",
     "2": ".07-.18",
     "3": ".07-.14"
    },
    "seeds": "2 parts x 3 fresh clouds",
    "fix": "averaged angle_avg3x_s3 is as good at 1x-3x (.06-.08)"
   },
   "metadata": "library/parts/angle_s2.json",
   "weights": "library/parts/angle_s2.pt"
  },
  {
   "id": "angle_s3",
   "declared": "angle_s3",
   "job": "angle",
   "label": "Encode steering as an angle",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(steer, 0); right legs through a half turn"
    ],
    "outputs": [
     "unit arrow at angle arccos(g)"
    ]
   },
   "bar": "the gain the twist makes (cos of the arrow angle) within RMSE 0.10, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "1x-only",
    "results": {
     "0.5": ".24-.70",
     "1": ".05",
     "2": ".07-.18",
     "3": ".07-.14"
    },
    "seeds": "2 parts x 3 fresh clouds",
    "fix": "averaged angle_avg3x_s3 is as good at 1x-3x (.06-.08)"
   },
   "metadata": "library/parts/angle_s3.json",
   "weights": "library/parts/angle_s3.pt"
  },
  {
   "id": "antenna_s1",
   "declared": "antenna_s1",
   "job": "antenna",
   "label": "React to feeler contact",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(steer in, 0)",
     "(left feeler, right feeler)"
    ],
    "outputs": [
     "steer out"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/antenna_s1.json",
   "weights": "library/parts/antenna_s1.pt"
  },
  {
   "id": "antenna_s2",
   "declared": "antenna_s2",
   "job": "antenna",
   "label": "React to feeler contact",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(steer in, 0)",
     "(left feeler, right feeler)"
    ],
    "outputs": [
     "steer out"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/antenna_s2.json",
   "weights": "library/parts/antenna_s2.pt"
  },
  {
   "id": "antenna_s3",
   "declared": "antenna_s3",
   "job": "antenna",
   "label": "React to feeler contact",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(steer in, 0)",
     "(left feeler, right feeler)"
    ],
    "outputs": [
     "steer out"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/antenna_s3.json",
   "weights": "library/parts/antenna_s3.pt"
  },
  {
   "id": "antenna_v2_s1",
   "declared": "antenna_v2_s1",
   "job": "antenna",
   "label": "React to feeler contact",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "P",
     "F",
     "P",
     "F",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(steer in, 0)",
     "(left feeler, right feeler)"
    ],
    "outputs": [
     "steer out"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/antenna_v2_s1.json",
   "weights": "library/parts/antenna_v2_s1.pt"
  },
  {
   "id": "antenna_v2_s2",
   "declared": "antenna_v2_s2",
   "job": "antenna",
   "label": "React to feeler contact",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "P",
     "F",
     "P",
     "F",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(steer in, 0)",
     "(left feeler, right feeler)"
    ],
    "outputs": [
     "steer out"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/antenna_v2_s2.json",
   "weights": "library/parts/antenna_v2_s2.pt"
  },
  {
   "id": "antenna_v2_s3",
   "declared": "antenna_v2_s3",
   "job": "antenna",
   "label": "React to feeler contact",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "P",
     "F",
     "P",
     "F",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(steer in, 0)",
     "(left feeler, right feeler)"
    ],
    "outputs": [
     "steer out"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/antenna_v2_s3.json",
   "weights": "library/parts/antenna_v2_s3.pt"
  },
  {
   "id": "antenna_v3_avg_s1",
   "declared": "antenna_v3_avg_s1",
   "job": "antenna",
   "label": "React to feeler contact",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(steer in, 0)",
     "(left feeler, right feeler)"
    ],
    "outputs": [
     "steer out"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/antenna_v3_avg_s1.json",
   "weights": "library/parts/antenna_v3_avg_s1.pt"
  },
  {
   "id": "antenna_v3_avg_s2",
   "declared": "antenna_v3_avg_s2",
   "job": "antenna",
   "label": "React to feeler contact",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(steer in, 0)",
     "(left feeler, right feeler)"
    ],
    "outputs": [
     "steer out"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/antenna_v3_avg_s2.json",
   "weights": "library/parts/antenna_v3_avg_s2.pt"
  },
  {
   "id": "antenna_v3_avg_s3",
   "declared": "antenna_v3_avg_s3",
   "job": "antenna",
   "label": "React to feeler contact",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(steer in, 0)",
     "(left feeler, right feeler)"
    ],
    "outputs": [
     "steer out"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/antenna_v3_avg_s3.json",
   "weights": "library/parts/antenna_v3_avg_s3.pt"
  },
  {
   "id": "antenna_v3_s1",
   "declared": "antenna_v3_s1",
   "job": "antenna",
   "label": "React to feeler contact",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(steer in, 0)",
     "(left feeler, right feeler)"
    ],
    "outputs": [
     "steer out"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/antenna_v3_s1.json",
   "weights": "library/parts/antenna_v3_s1.pt"
  },
  {
   "id": "antenna_v3_s2",
   "declared": "antenna_v3_s2",
   "job": "antenna",
   "label": "React to feeler contact",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(steer in, 0)",
     "(left feeler, right feeler)"
    ],
    "outputs": [
     "steer out"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/antenna_v3_s2.json",
   "weights": "library/parts/antenna_v3_s2.pt"
  },
  {
   "id": "antenna_v3_s3",
   "declared": "antenna_v3_s3",
   "job": "antenna",
   "label": "React to feeler contact",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(steer in, 0)",
     "(left feeler, right feeler)"
    ],
    "outputs": [
     "steer out"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/antenna_v3_s3.json",
   "weights": "library/parts/antenna_v3_s3.pt"
  },
  {
   "id": "antscan_avg_s1",
   "declared": "antscan_avg_s1",
   "job": "antscan",
   "label": "Steer from paired feelers",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(steer in, 0)",
     "own (left) feeler arrow t(sin phi, cos phi)",
     "other (right) feeler arrow"
    ],
    "outputs": [
     "steer out"
    ],
    "pair": "mirror pair: steer = (g(x) - g(mirror x)) / 2"
   },
   "bar": "RMSE to the teacher <= 0.10 on held-out arena windows at 1x",
   "held": null,
   "density": null,
   "metadata": "library/parts/antscan_avg_s1.json",
   "weights": "library/parts/antscan_avg_s1.pt"
  },
  {
   "id": "antscan_avg_s2",
   "declared": "antscan_avg_s2",
   "job": "antscan",
   "label": "Steer from paired feelers",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(steer in, 0)",
     "own (left) feeler arrow t(sin phi, cos phi)",
     "other (right) feeler arrow"
    ],
    "outputs": [
     "steer out"
    ],
    "pair": "mirror pair: steer = (g(x) - g(mirror x)) / 2"
   },
   "bar": "RMSE to the teacher <= 0.10 on held-out arena windows at 1x",
   "held": null,
   "density": null,
   "metadata": "library/parts/antscan_avg_s2.json",
   "weights": "library/parts/antscan_avg_s2.pt"
  },
  {
   "id": "bearing_s1",
   "declared": "bearing_s1",
   "job": "bearing",
   "label": "Locate a light source",
   "shelf": "senses",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 1,
   "port": {
    "slots": "ring of N slices, mirror-paired",
    "fields": [
     "brightness per ommatidium"
    ],
    "outputs": [
     "arrow over the ring (field-port arrow)"
    ]
   },
   "bar": "as judged by the vision thread (PR 36)",
   "held": null,
   "density": {
    "verdict": "superseded",
    "fix": "superseded by the averaged mirror-pair eye (vision/chiasm.py ARM=mirpair): holds 1x-3x, 0.5x 7-17 deg"
   },
   "metadata": "library/parts/bearing_s1.json",
   "weights": "library/parts/bearing_s1.pt"
  },
  {
   "id": "bearing_s2",
   "declared": "bearing_s2",
   "job": "bearing",
   "label": "Locate a light source",
   "shelf": "senses",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 2,
   "port": {
    "slots": "ring of N slices, mirror-paired",
    "fields": [
     "brightness per ommatidium"
    ],
    "outputs": [
     "arrow over the ring (field-port arrow)"
    ]
   },
   "bar": "as judged by the vision thread (PR 36)",
   "held": null,
   "density": {
    "verdict": "superseded",
    "fix": "superseded by the averaged mirror-pair eye (vision/chiasm.py ARM=mirpair): holds 1x-3x, 0.5x 7-17 deg"
   },
   "metadata": "library/parts/bearing_s2.json",
   "weights": "library/parts/bearing_s2.pt"
  },
  {
   "id": "bearing_s3",
   "declared": "bearing_s3",
   "job": "bearing",
   "label": "Locate a light source",
   "shelf": "senses",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 3,
   "port": {
    "slots": "ring of N slices, mirror-paired",
    "fields": [
     "brightness per ommatidium"
    ],
    "outputs": [
     "arrow over the ring (field-port arrow)"
    ]
   },
   "bar": "as judged by the vision thread (PR 36)",
   "held": null,
   "density": {
    "verdict": "superseded",
    "fix": "superseded by the averaged mirror-pair eye (vision/chiasm.py ARM=mirpair): holds 1x-3x, 0.5x 7-17 deg"
   },
   "metadata": "library/parts/bearing_s3.json",
   "weights": "library/parts/bearing_s3.pt"
  },
  {
   "id": "bendcord_avg_f1_s1",
   "declared": "bendcord_avg_f1_s1",
   "job": "bendcord",
   "label": "Carry a bend along the body",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "piece test (one piece of 4 slices behind a field slice, input held 60 ticks at 21 levels in [-1, 1]) at 1x: mean |error| < 0.015, worst < 0.04 (the shelf relay s1, summed, has 0.013 / 0.025)",
   "held": null,
   "density": null,
   "metadata": "library/parts/bendcord_avg_f1_s1.json",
   "weights": "library/parts/bendcord_avg_f1_s1.pt"
  },
  {
   "id": "bendcord_avg_f2_s1",
   "declared": "bendcord_avg_f2_s1",
   "job": "bendcord",
   "label": "Carry a bend along the body",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "piece test (one piece of 4 slices behind a field slice, input held 60 ticks at 21 levels in [-1, 1]) at 1x: mean |error| < 0.015, worst < 0.04 (the shelf relay s1, summed, has 0.013 / 0.025)",
   "held": null,
   "density": null,
   "metadata": "library/parts/bendcord_avg_f2_s1.json",
   "weights": "library/parts/bendcord_avg_f2_s1.pt"
  },
  {
   "id": "bendcord_avg_f2_s2",
   "declared": "bendcord_avg_f2_s2",
   "job": "bendcord",
   "label": "Carry a bend along the body",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "piece test (one piece of 4 slices behind a field slice, input held 60 ticks at 21 levels in [-1, 1]) at 1x: mean |error| < 0.015, worst < 0.04 (the shelf relay s1, summed, has 0.013 / 0.025)",
   "held": null,
   "density": null,
   "metadata": "library/parts/bendcord_avg_f2_s2.json",
   "weights": "library/parts/bendcord_avg_f2_s2.pt"
  },
  {
   "id": "bendcord_avg_f3_s1",
   "declared": "bendcord_avg_f3_s1",
   "job": "bendcord",
   "label": "Carry a bend along the body",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "piece test (one piece of 4 slices behind a field slice, input held 60 ticks at 21 levels in [-1, 1]) at 1x: mean |error| < 0.015, worst < 0.04 (the shelf relay s1, summed, has 0.013 / 0.025)",
   "held": null,
   "density": null,
   "metadata": "library/parts/bendcord_avg_f3_s1.json",
   "weights": "library/parts/bendcord_avg_f3_s1.pt"
  },
  {
   "id": "bit_chain_b2_s1",
   "declared": "bit_chain_b2_s1",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": false,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_chain_b2_s1.json",
   "weights": "library/parts/bit_chain_b2_s1.pt"
  },
  {
   "id": "bit_chain_s1",
   "declared": "bit_chain_s1",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": false,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_chain_s1.json",
   "weights": "library/parts/bit_chain_s1.pt"
  },
  {
   "id": "bit_ring_b2_s1",
   "declared": "bit_ring_b2_s1",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_b2_s1.json",
   "weights": "library/parts/bit_ring_b2_s1.pt"
  },
  {
   "id": "bit_ring_b2_s2",
   "declared": "bit_ring_b2_s2",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_b2_s2.json",
   "weights": "library/parts/bit_ring_b2_s2.pt"
  },
  {
   "id": "bit_ring_b2_s3",
   "declared": "bit_ring_b2_s3",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_b2_s3.json",
   "weights": "library/parts/bit_ring_b2_s3.pt"
  },
  {
   "id": "bit_ring_b3_s1",
   "declared": "bit_ring_b3_s1",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_b3_s1.json",
   "weights": "library/parts/bit_ring_b3_s1.pt"
  },
  {
   "id": "bit_ring_b3_s2",
   "declared": "bit_ring_b3_s2",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_b3_s2.json",
   "weights": "library/parts/bit_ring_b3_s2.pt"
  },
  {
   "id": "bit_ring_b3_s3",
   "declared": "bit_ring_b3_s3",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_b3_s3.json",
   "weights": "library/parts/bit_ring_b3_s3.pt"
  },
  {
   "id": "bit_ring_b3_s4",
   "declared": "bit_ring_b3_s4",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_b3_s4.json",
   "weights": "library/parts/bit_ring_b3_s4.pt"
  },
  {
   "id": "bit_ring_b3x_s1",
   "declared": "bit_ring_b3x_s1",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_b3x_s1.json",
   "weights": "library/parts/bit_ring_b3x_s1.pt"
  },
  {
   "id": "bit_ring_b3x_s2",
   "declared": "bit_ring_b3x_s2",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_b3x_s2.json",
   "weights": "library/parts/bit_ring_b3x_s2.pt"
  },
  {
   "id": "bit_ring_b4_s1",
   "declared": "bit_ring_b4_s1",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_b4_s1.json",
   "weights": "library/parts/bit_ring_b4_s1.pt"
  },
  {
   "id": "bit_ring_b4_s2",
   "declared": "bit_ring_b4_s2",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "70-98% sign right",
     "1": "95-97%",
     "2": "94-97%",
     "3": "95-97%"
    },
    "seeds": "1 ready lineage",
    "fix": "untried: field part"
   },
   "metadata": "library/parts/bit_ring_b4_s2.json",
   "weights": "library/parts/bit_ring_b4_s2.pt"
  },
  {
   "id": "bit_ring_b4f_s3",
   "declared": "bit_ring_b4f_s3",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_b4f_s3.json",
   "weights": "library/parts/bit_ring_b4f_s3.pt"
  },
  {
   "id": "bit_ring_b4f_s4",
   "declared": "bit_ring_b4f_s4",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_b4f_s4.json",
   "weights": "library/parts/bit_ring_b4f_s4.pt"
  },
  {
   "id": "bit_ring_s1",
   "declared": "bit_ring_s1",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_s1.json",
   "weights": "library/parts/bit_ring_s1.pt"
  },
  {
   "id": "bit_ring_s2",
   "declared": "bit_ring_s2",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_s2.json",
   "weights": "library/parts/bit_ring_s2.pt"
  },
  {
   "id": "bit_ring_s3",
   "declared": "bit_ring_s3",
   "job": "bit",
   "label": "Store one bit",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "loop": true,
    "fields": [
     "(write c, 0)"
    ],
    "outputs": [
     "every part slice: the bit (x = 0.8 sign of the last write, 0 before)"
    ],
    "note": "any n: tested 3-16"
   },
   "bar": "sign right (|x| > .3, or |x| < .3 before any write) on >= 99% of scored ticks at 1x-3x, n 3-16, gaps 60-400",
   "held": null,
   "density": null,
   "metadata": "library/parts/bit_ring_s3.json",
   "weights": "library/parts/bit_ring_s3.pt"
  },
  {
   "id": "choose_avg_s1",
   "declared": "choose_avg_s1",
   "job": "choose",
   "label": "Select one location",
   "shelf": "decisions",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": {
    "slots": "ring of N columns, one shared part",
    "fields": [
     "field value per column",
     "hub: mean of the read-outs one tick earlier"
    ],
    "outputs": [
     "read-out per column: one bump at the chosen peak, height = its value; answer = ring arrow"
    ]
   },
   "bar": "'one' >= 0.9 at N 16 1x-3x, also on ties; in the web as good as the hand pick",
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/choose_avg_s1.json",
   "weights": "library/parts/choose_avg_s1.pt"
  },
  {
   "id": "choose_avg_s2",
   "declared": "choose_avg_s2",
   "job": "choose",
   "label": "Select one location",
   "shelf": "decisions",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 2,
   "port": {
    "slots": "ring of N columns, one shared part",
    "fields": [
     "field value per column",
     "hub: mean of the read-outs one tick earlier"
    ],
    "outputs": [
     "read-out per column: one bump at the chosen peak, height = its value; answer = ring arrow"
    ]
   },
   "bar": "'one' >= 0.9 at N 16 1x-3x, also on ties; in the web as good as the hand pick",
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/choose_avg_s2.json",
   "weights": "library/parts/choose_avg_s2.pt"
  },
  {
   "id": "choose_avg_s3",
   "declared": "choose_avg_s3",
   "job": "choose",
   "label": "Select one location",
   "shelf": "decisions",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 3,
   "port": {
    "slots": "ring of N columns, one shared part",
    "fields": [
     "field value per column",
     "hub: mean of the read-outs one tick earlier"
    ],
    "outputs": [
     "read-out per column: one bump at the chosen peak, height = its value; answer = ring arrow"
    ]
   },
   "bar": "'one' >= 0.9 at N 16 1x-3x, also on ties; in the web as good as the hand pick",
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/choose_avg_s3.json",
   "weights": "library/parts/choose_avg_s3.pt"
  },
  {
   "id": "choose_nohub_avg_s1",
   "declared": "choose_nohub_avg_s1",
   "job": "choose",
   "label": "Select one location",
   "shelf": "decisions",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": {
    "slots": "ring of N columns, one shared part",
    "fields": [
     "field value per column"
    ],
    "outputs": [
     "read-out per column: one bump at the chosen peak, height = its value; answer = ring arrow"
    ]
   },
   "bar": "'one' >= 0.9 at N 16 1x-3x, also on ties; in the web as good as the hand pick",
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/choose_nohub_avg_s1.json",
   "weights": "library/parts/choose_nohub_avg_s1.pt"
  },
  {
   "id": "commit_big8k_avg_s1",
   "declared": "commit_big8k_avg_s1",
   "job": "commit",
   "label": "Maintain a side choice",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(side, held strength)"
    ],
    "outputs": [
     "held turn"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": null,
   "metadata": "library/parts/commit_big8k_avg_s1.json",
   "weights": "library/parts/commit_big8k_avg_s1.pt"
  },
  {
   "id": "commit_big8k_avg_s2",
   "declared": "commit_big8k_avg_s2",
   "job": "commit",
   "label": "Maintain a side choice",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(side, held strength)"
    ],
    "outputs": [
     "held turn"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": null,
   "metadata": "library/parts/commit_big8k_avg_s2.json",
   "weights": "library/parts/commit_big8k_avg_s2.pt"
  },
  {
   "id": "commit_big8k_avg_s3",
   "declared": "commit_big8k_avg_s3",
   "job": "commit",
   "label": "Maintain a side choice",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(side, held strength)"
    ],
    "outputs": [
     "held turn"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": null,
   "metadata": "library/parts/commit_big8k_avg_s3.json",
   "weights": "library/parts/commit_big8k_avg_s3.pt"
  },
  {
   "id": "compare_g4_avg_s1",
   "declared": "compare_g4_avg_s1",
   "job": "compare",
   "label": "Tell whether one level is above another",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(GIN x a, 0)",
     "(GIN x b, 0)"
    ],
    "outputs": [
     "s = sign(a - b), one tick late"
    ],
    "gain": 4.0
   },
   "bar": "composed rest latch agrees with the hand latch >= 0.97 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": {
    "verdict": "fails-own-bar",
    "results": {
     "0.5": "sign 0.913, latch rec 0.954 syn 0.960",
     "1": "sign 0.965, latch rec 0.992 syn 0.968",
     "2": "sign 0.952, latch rec 0.984 syn 0.967",
     "3": "sign 0.941, latch rec 0.933 syn 0.953"
    },
    "seeds": "3 seeds (s1-s3) x 2 fresh draws per density; schooled at 0.5-3x with jitter 0.05"
   },
   "metadata": "library/parts/compare_g4_avg_s1.json",
   "weights": "library/parts/compare_g4_avg_s1.pt"
  },
  {
   "id": "compare_g4_avg_s2",
   "declared": "compare_g4_avg_s2",
   "job": "compare",
   "label": "Tell whether one level is above another",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(GIN x a, 0)",
     "(GIN x b, 0)"
    ],
    "outputs": [
     "s = sign(a - b), one tick late"
    ],
    "gain": 4.0
   },
   "bar": "composed rest latch agrees with the hand latch >= 0.97 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": {
    "verdict": "fails-own-bar",
    "results": {
     "0.5": "sign 0.883, latch rec 0.911 syn 0.870",
     "1": "sign 0.951, latch rec 0.977 syn 0.967",
     "2": "sign 0.929, latch rec 0.991 syn 0.965",
     "3": "sign 0.934, latch rec 0.958 syn 0.957"
    },
    "seeds": "3 seeds (s1-s3) x 2 fresh draws per density; schooled at 0.5-3x with jitter 0.05"
   },
   "metadata": "library/parts/compare_g4_avg_s2.json",
   "weights": "library/parts/compare_g4_avg_s2.pt"
  },
  {
   "id": "compare_g4_avg_s3",
   "declared": "compare_g4_avg_s3",
   "job": "compare",
   "label": "Tell whether one level is above another",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(GIN x a, 0)",
     "(GIN x b, 0)"
    ],
    "outputs": [
     "s = sign(a - b), one tick late"
    ],
    "gain": 4.0
   },
   "bar": "composed rest latch agrees with the hand latch >= 0.97 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": {
    "verdict": "fails-own-bar",
    "results": {
     "0.5": "sign 0.944, latch rec 0.942 syn 0.949",
     "1": "sign 0.961, latch rec 0.987 syn 0.968",
     "2": "sign 0.942, latch rec 0.997 syn 0.967",
     "3": "sign 0.942, latch rec 0.957 syn 0.958"
    },
    "seeds": "3 seeds (s1-s3) x 2 fresh draws per density; schooled at 0.5-3x with jitter 0.05"
   },
   "metadata": "library/parts/compare_g4_avg_s3.json",
   "weights": "library/parts/compare_g4_avg_s3.pt"
  },
  {
   "id": "copyrot_avg_s1",
   "declared": "copyrot_avg_s1",
   "job": "follow",
   "label": "Follow a neighbouring bend",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(own command / scale, 0)"
    ],
    "outputs": [
     "own rotation / steady gain"
    ],
    "lag": 1
   },
   "bar": null,
   "held": "rung 6 lead: needs an independent verdict (verification pool) before ready",
   "density": null,
   "metadata": "library/parts/copyrot_avg_s1.json",
   "weights": "library/parts/copyrot_avg_s1.pt"
  },
  {
   "id": "copyrot_avg_s2",
   "declared": "copyrot_avg_s2",
   "job": "follow",
   "label": "Follow a neighbouring bend",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(own command / scale, 0)"
    ],
    "outputs": [
     "own rotation / steady gain"
    ],
    "lag": 1
   },
   "bar": null,
   "held": "rung 6 lead: needs an independent verdict (verification pool) before ready",
   "density": null,
   "metadata": "library/parts/copyrot_avg_s2.json",
   "weights": "library/parts/copyrot_avg_s2.pt"
  },
  {
   "id": "copyrot_avg_s3",
   "declared": "copyrot_avg_s3",
   "job": "follow",
   "label": "Follow a neighbouring bend",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(own command / scale, 0)"
    ],
    "outputs": [
     "own rotation / steady gain"
    ],
    "lag": 1
   },
   "bar": null,
   "held": "rung 6 lead: needs an independent verdict (verification pool) before ready",
   "density": null,
   "metadata": "library/parts/copyrot_avg_s3.json",
   "weights": "library/parts/copyrot_avg_s3.pt"
  },
  {
   "id": "effort_lp94_s1",
   "declared": "effort_lp94_s1",
   "job": "effort low-pass",
   "label": "Smooth the effort signal",
   "shelf": "drives",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "arrow x = y, the low-pass of field arrow x"
   },
   "bar": "rmse < .05 at 1/2x-3x",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".032-.046",
     "1": ".023-.027",
     "2": ".022-.027",
     "3": ".024-.026"
    },
    "seeds": "3 seeds (s2 misses 0.5x)"
   },
   "metadata": "library/parts/effort_lp94_s1.json",
   "weights": "library/parts/effort_lp94_s1.pt"
  },
  {
   "id": "effort_lp94_s2",
   "declared": "effort_lp94_s2",
   "job": "effort low-pass",
   "label": "Smooth the effort signal",
   "shelf": "drives",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "arrow x = y, the low-pass of field arrow x"
   },
   "bar": "rmse < .05 at 1/2x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/effort_lp94_s2.json",
   "weights": "library/parts/effort_lp94_s2.pt"
  },
  {
   "id": "effort_lp94_s3",
   "declared": "effort_lp94_s3",
   "job": "effort low-pass",
   "label": "Smooth the effort signal",
   "shelf": "drives",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "arrow x = y, the low-pass of field arrow x"
   },
   "bar": "rmse < .05 at 1/2x-3x",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".032-.046",
     "1": ".023-.027",
     "2": ".022-.027",
     "3": ".024-.026"
    },
    "seeds": "3 seeds (s2 misses 0.5x)"
   },
   "metadata": "library/parts/effort_lp94_s3.json",
   "weights": "library/parts/effort_lp94_s3.pt"
  },
  {
   "id": "fin_es_field_s1",
   "declared": "fin_es_field_s1",
   "job": "fin",
   "label": "Control a fin",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(wave y, steer s) at the joint"
    ],
    "outputs": [
     "bend / 0.533 rad"
    ]
   },
   "bar": "course speed >= 0.9 x hand glue at 1x, 2x, 3x density (fresh courses)",
   "held": true,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "4.28-4.45 m/s",
     "1": "4.36-4.49",
     "2": "",
     "3": ""
    },
    "seeds": "3 seeds",
    "fix": "held in the pond (16.6-25 vs 28-29 food/min at 1x): fails its board, not density"
   },
   "metadata": "library/parts/fin_es_field_s1.json",
   "weights": "library/parts/fin_es_field_s1.pt"
  },
  {
   "id": "fin_es_field_s2",
   "declared": "fin_es_field_s2",
   "job": "fin",
   "label": "Control a fin",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(wave y, steer s) at the joint"
    ],
    "outputs": [
     "bend / 0.533 rad"
    ]
   },
   "bar": "course speed >= 0.9 x hand glue at 1x, 2x, 3x density (fresh courses)",
   "held": true,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "4.28-4.45 m/s",
     "1": "4.36-4.49",
     "2": "",
     "3": ""
    },
    "seeds": "3 seeds",
    "fix": "held in the pond (16.6-25 vs 28-29 food/min at 1x): fails its board, not density"
   },
   "metadata": "library/parts/fin_es_field_s2.json",
   "weights": "library/parts/fin_es_field_s2.pt"
  },
  {
   "id": "fin_es_field_s3",
   "declared": "fin_es_field_s3",
   "job": "fin",
   "label": "Control a fin",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(wave y, steer s) at the joint"
    ],
    "outputs": [
     "bend / 0.533 rad"
    ]
   },
   "bar": "course speed >= 0.9 x hand glue at 1x, 2x, 3x density (fresh courses)",
   "held": true,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "4.28-4.45 m/s",
     "1": "4.36-4.49",
     "2": "",
     "3": ""
    },
    "seeds": "3 seeds",
    "fix": "held in the pond (16.6-25 vs 28-29 food/min at 1x): fails its board, not density"
   },
   "metadata": "library/parts/fin_es_field_s3.json",
   "weights": "library/parts/fin_es_field_s3.pt"
  },
  {
   "id": "fin_es_s1",
   "declared": "fin_es_s1",
   "job": "fin",
   "label": "Control a fin",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(wave y, steer s) at the joint"
    ],
    "outputs": [
     "bend / 0.533 rad"
    ]
   },
   "bar": "course speed >= 0.9 x hand glue at 1x, 2x, 3x density (fresh courses)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "sup .14-.27; ES 3.71-4.06 m/s (hand 3.29)",
     "1": "sup .013-.043; ES 4.51-4.56",
     "2": "ES 4.26-4.44",
     "3": "ES 4.22-4.49"
    },
    "seeds": "3 seeds",
    "fix": "fin_sup_field holds 0.5x on the teacher; in the water the ES fin beats hand glue at every density incl. 0.5x"
   },
   "metadata": "library/parts/fin_es_s1.json",
   "weights": "library/parts/fin_es_s1.pt"
  },
  {
   "id": "fin_es_s2",
   "declared": "fin_es_s2",
   "job": "fin",
   "label": "Control a fin",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(wave y, steer s) at the joint"
    ],
    "outputs": [
     "bend / 0.533 rad"
    ]
   },
   "bar": "course speed >= 0.9 x hand glue at 1x, 2x, 3x density (fresh courses)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "sup .14-.27; ES 3.71-4.06 m/s (hand 3.29)",
     "1": "sup .013-.043; ES 4.51-4.56",
     "2": "ES 4.26-4.44",
     "3": "ES 4.22-4.49"
    },
    "seeds": "3 seeds",
    "fix": "fin_sup_field holds 0.5x on the teacher; in the water the ES fin beats hand glue at every density incl. 0.5x"
   },
   "metadata": "library/parts/fin_es_s2.json",
   "weights": "library/parts/fin_es_s2.pt"
  },
  {
   "id": "fin_es_s3",
   "declared": "fin_es_s3",
   "job": "fin",
   "label": "Control a fin",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(wave y, steer s) at the joint"
    ],
    "outputs": [
     "bend / 0.533 rad"
    ]
   },
   "bar": "course speed >= 0.9 x hand glue at 1x, 2x, 3x density (fresh courses)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "sup .14-.27; ES 3.71-4.06 m/s (hand 3.29)",
     "1": "sup .013-.043; ES 4.51-4.56",
     "2": "ES 4.26-4.44",
     "3": "ES 4.22-4.49"
    },
    "seeds": "3 seeds",
    "fix": "fin_sup_field holds 0.5x on the teacher; in the water the ES fin beats hand glue at every density incl. 0.5x"
   },
   "metadata": "library/parts/fin_es_s3.json",
   "weights": "library/parts/fin_es_s3.pt"
  },
  {
   "id": "fin_sup_field_s1",
   "declared": "fin_sup_field_s1",
   "job": "fin",
   "label": "Control a fin",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(wave y, steer s) at the joint"
    ],
    "outputs": [
     "bend / 0.533 rad"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late at 1x, 2x, 3x density",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".039-.044",
     "1": ".031-.047",
     "2": ".031-.047",
     "3": ".031-.047"
    },
    "seeds": "3 seeds"
   },
   "metadata": "library/parts/fin_sup_field_s1.json",
   "weights": "library/parts/fin_sup_field_s1.pt"
  },
  {
   "id": "fin_sup_field_s2",
   "declared": "fin_sup_field_s2",
   "job": "fin",
   "label": "Control a fin",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(wave y, steer s) at the joint"
    ],
    "outputs": [
     "bend / 0.533 rad"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late at 1x, 2x, 3x density",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".039-.044",
     "1": ".031-.047",
     "2": ".031-.047",
     "3": ".031-.047"
    },
    "seeds": "3 seeds"
   },
   "metadata": "library/parts/fin_sup_field_s2.json",
   "weights": "library/parts/fin_sup_field_s2.pt"
  },
  {
   "id": "fin_sup_field_s3",
   "declared": "fin_sup_field_s3",
   "job": "fin",
   "label": "Control a fin",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(wave y, steer s) at the joint"
    ],
    "outputs": [
     "bend / 0.533 rad"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late at 1x, 2x, 3x density",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".039-.044",
     "1": ".031-.047",
     "2": ".031-.047",
     "3": ".031-.047"
    },
    "seeds": "3 seeds"
   },
   "metadata": "library/parts/fin_sup_field_s3.json",
   "weights": "library/parts/fin_sup_field_s3.pt"
  },
  {
   "id": "fin_sup_s1",
   "declared": "fin_sup_s1",
   "job": "fin",
   "label": "Control a fin",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(wave y, steer s) at the joint"
    ],
    "outputs": [
     "bend / 0.533 rad"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late at 1x, 2x, 3x density",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "sup .14-.27; ES 3.71-4.06 m/s (hand 3.29)",
     "1": "sup .013-.043; ES 4.51-4.56",
     "2": "ES 4.26-4.44",
     "3": "ES 4.22-4.49"
    },
    "seeds": "3 seeds",
    "fix": "fin_sup_field holds 0.5x on the teacher; in the water the ES fin beats hand glue at every density incl. 0.5x"
   },
   "metadata": "library/parts/fin_sup_s1.json",
   "weights": "library/parts/fin_sup_s1.pt"
  },
  {
   "id": "fin_sup_s2",
   "declared": "fin_sup_s2",
   "job": "fin",
   "label": "Control a fin",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(wave y, steer s) at the joint"
    ],
    "outputs": [
     "bend / 0.533 rad"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late at 1x, 2x, 3x density",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "sup .14-.27; ES 3.71-4.06 m/s (hand 3.29)",
     "1": "sup .013-.043; ES 4.51-4.56",
     "2": "ES 4.26-4.44",
     "3": "ES 4.22-4.49"
    },
    "seeds": "3 seeds",
    "fix": "fin_sup_field holds 0.5x on the teacher; in the water the ES fin beats hand glue at every density incl. 0.5x"
   },
   "metadata": "library/parts/fin_sup_s2.json",
   "weights": "library/parts/fin_sup_s2.pt"
  },
  {
   "id": "fin_sup_s3",
   "declared": "fin_sup_s3",
   "job": "fin",
   "label": "Control a fin",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(wave y, steer s) at the joint"
    ],
    "outputs": [
     "bend / 0.533 rad"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late at 1x, 2x, 3x density",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "sup .14-.27; ES 3.71-4.06 m/s (hand 3.29)",
     "1": "sup .013-.043; ES 4.51-4.56",
     "2": "ES 4.26-4.44",
     "3": "ES 4.22-4.49"
    },
    "seeds": "3 seeds",
    "fix": "fin_sup_field holds 0.5x on the teacher; in the water the ES fin beats hand glue at every density incl. 0.5x"
   },
   "metadata": "library/parts/fin_sup_s3.json",
   "weights": "library/parts/fin_sup_s3.pt"
  },
  {
   "id": "follow_avg_s1",
   "declared": "follow_avg_s1",
   "job": "follow",
   "label": "Follow a neighbouring bend",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(leading neighbour bend / BMAX, 0)"
    ],
    "outputs": [
     "own bend target / BMAX"
    ],
    "lag": 1
   },
   "bar": "RMSE to the teacher < 0.1 at 1x, 2x, 3x; in the bend board as good as the hand follow-the-leader rule (library/bendsteer.py ARM=leaky)",
   "held": "trained alone, steady gain not 1: grows down the body (16 segments 12.4 / 3.1); fine-tuned as follow_chain_avg_s1",
   "density": null,
   "metadata": "library/parts/follow_avg_s1.json",
   "weights": "library/parts/follow_avg_s1.pt"
  },
  {
   "id": "follow_avg_s2",
   "declared": "follow_avg_s2",
   "job": "follow",
   "label": "Follow a neighbouring bend",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(leading neighbour bend / BMAX, 0)"
    ],
    "outputs": [
     "own bend target / BMAX"
    ],
    "lag": 1
   },
   "bar": "RMSE to the teacher < 0.1 at 1x, 2x, 3x; in the bend board as good as the hand follow-the-leader rule (library/bendsteer.py ARM=leaky)",
   "held": "trained alone, steady gain not 1: grows down the body (16 segments 15.9 / 14.5); fine-tuned as follow_chain_avg_s2",
   "density": null,
   "metadata": "library/parts/follow_avg_s2.json",
   "weights": "library/parts/follow_avg_s2.pt"
  },
  {
   "id": "follow_avg_s3",
   "declared": "follow_avg_s3",
   "job": "follow",
   "label": "Follow a neighbouring bend",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(leading neighbour bend / BMAX, 0)"
    ],
    "outputs": [
     "own bend target / BMAX"
    ],
    "lag": 1
   },
   "bar": "RMSE to the teacher < 0.1 at 1x, 2x, 3x; in the bend board as good as the hand follow-the-leader rule (library/bendsteer.py ARM=leaky)",
   "held": "trained alone, steady gain not 1: grows down the body (16 segments 16.2 / 10.2); fine-tuned as follow_chain_avg_s3",
   "density": null,
   "metadata": "library/parts/follow_avg_s3.json",
   "weights": "library/parts/follow_avg_s3.pt"
  },
  {
   "id": "follow_chain_avg_s1",
   "declared": "follow_chain_avg_s1",
   "job": "follow",
   "label": "Follow a neighbouring bend",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(leading neighbour bend / BMAX, 0)"
    ],
    "outputs": [
     "own bend target / BMAX"
    ],
    "lag": 1
   },
   "bar": "RMSE to the teacher < 0.1 at 1x, 2x, 3x; in the bend board as good as the hand follow-the-leader rule (library/bendsteer.py ARM=leaky)",
   "held": "tail first at 16 segments the body coils (9.7 food; 12 segments 17.9 / 16.2)",
   "density": null,
   "metadata": "library/parts/follow_chain_avg_s1.json",
   "weights": "library/parts/follow_chain_avg_s1.pt"
  },
  {
   "id": "follow_chain_avg_s2",
   "declared": "follow_chain_avg_s2",
   "job": "follow",
   "label": "Follow a neighbouring bend",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(leading neighbour bend / BMAX, 0)"
    ],
    "outputs": [
     "own bend target / BMAX"
    ],
    "lag": 1
   },
   "bar": "RMSE to the teacher < 0.1 at 1x, 2x, 3x; in the bend board as good as the hand follow-the-leader rule (library/bendsteer.py ARM=leaky)",
   "held": "tail first at 16 segments the body coils (8.4 food; 12 segments 18.3 / 16.9)",
   "density": null,
   "metadata": "library/parts/follow_chain_avg_s2.json",
   "weights": "library/parts/follow_chain_avg_s2.pt"
  },
  {
   "id": "follow_chain_avg_s3",
   "declared": "follow_chain_avg_s3",
   "job": "follow",
   "label": "Follow a neighbouring bend",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(leading neighbour bend / BMAX, 0)"
    ],
    "outputs": [
     "own bend target / BMAX"
    ],
    "lag": 1
   },
   "bar": "in the bend board at 6, 12 and 16 segments, head and tail first: above the relay board and within 1 food of the hand follow-the-leader rule; offline single-cell RMSE < 0.10 at 1x-3x",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".085-.107 RMSE; board 15.1/14.7 food",
     "1": ".069; board 17.6/16.3",
     "2": "board 17.2/16.3",
     "3": "board 15.9/15.9"
    },
    "seeds": "1 ready seed of 3"
   },
   "metadata": "library/parts/follow_chain_avg_s3.json",
   "weights": "library/parts/follow_chain_avg_s3.pt"
  },
  {
   "id": "foppose_L1H3_s1",
   "declared": "foppose_L1H3_s1",
   "job": "oppose",
   "label": "oppose",
   "shelf": "unassigned",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow"
   },
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/foppose_L1H3_s1.json",
   "weights": "library/parts/foppose_L1H3_s1.pt"
  },
  {
   "id": "foppose_L1H3_s2",
   "declared": "foppose_L1H3_s2",
   "job": "oppose",
   "label": "oppose",
   "shelf": "unassigned",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow"
   },
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/foppose_L1H3_s2.json",
   "weights": "library/parts/foppose_L1H3_s2.pt"
  },
  {
   "id": "foppose_L1H3_s3",
   "declared": "foppose_L1H3_s3",
   "job": "oppose",
   "label": "oppose",
   "shelf": "unassigned",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow"
   },
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/foppose_L1H3_s3.json",
   "weights": "library/parts/foppose_L1H3_s3.pt"
  },
  {
   "id": "frelay_L1H3_s1",
   "declared": "frelay_L1H3_s1",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": true,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".92-1.00 (12 slices); 24 slices .46-1.00",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "2 of 4 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/frelay_L1H3_s1.json",
   "weights": "library/parts/frelay_L1H3_s1.pt"
  },
  {
   "id": "frelay_L1H3_s2",
   "declared": "frelay_L1H3_s2",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": true,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": null,
   "held": null,
   "density": {
    "verdict": "fails-own-bar",
    "results": {
     "0.5": ".25-1.00",
     "1": ".42-1.00",
     "2": ".67-1.00",
     "3": ".83-1.00"
    },
    "seeds": "2 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/frelay_L1H3_s2.json",
   "weights": "library/parts/frelay_L1H3_s2.pt"
  },
  {
   "id": "frelay_L1H3_s3",
   "declared": "frelay_L1H3_s3",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": true,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".92-1.00 (12 slices); 24 slices .46-1.00",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "2 of 4 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/frelay_L1H3_s3.json",
   "weights": "library/parts/frelay_L1H3_s3.pt"
  },
  {
   "id": "frelay_L1H3_s4",
   "declared": "frelay_L1H3_s4",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": true,
   "seed": 4,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": null,
   "held": null,
   "density": {
    "verdict": "fails-own-bar",
    "results": {
     "0.5": ".25-1.00",
     "1": ".42-1.00",
     "2": ".67-1.00",
     "3": ".83-1.00"
    },
    "seeds": "2 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/frelay_L1H3_s4.json",
   "weights": "library/parts/frelay_L1H3_s4.pt"
  },
  {
   "id": "fsum_L1H3_s1",
   "declared": "fsum_L1H3_s1",
   "job": "sum",
   "label": "Add arrows",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow"
   },
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".05-.08",
     "1": ".03-.04",
     "2": ".03-.04",
     "3": ".03-.04"
    },
    "seeds": "3 seeds x 3 clouds (s2 misses 0.5x by .004)"
   },
   "metadata": "library/parts/fsum_L1H3_s1.json",
   "weights": "library/parts/fsum_L1H3_s1.pt"
  },
  {
   "id": "fsum_L1H3_s2",
   "declared": "fsum_L1H3_s2",
   "job": "sum",
   "label": "Add arrows",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow"
   },
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/fsum_L1H3_s2.json",
   "weights": "library/parts/fsum_L1H3_s2.pt"
  },
  {
   "id": "fsum_L1H3_s3",
   "declared": "fsum_L1H3_s3",
   "job": "sum",
   "label": "Add arrows",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow"
   },
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".05-.08",
     "1": ".03-.04",
     "2": ".03-.04",
     "3": ".03-.04"
    },
    "seeds": "3 seeds x 3 clouds (s2 misses 0.5x by .004)"
   },
   "metadata": "library/parts/fsum_L1H3_s3.json",
   "weights": "library/parts/fsum_L1H3_s3.pt"
  },
  {
   "id": "fsum_free_s1",
   "declared": "fsum_free_s1",
   "job": "sum",
   "label": "Add arrows",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": null,
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/fsum_free_s1.json",
   "weights": "library/parts/fsum_free_s1.pt"
  },
  {
   "id": "fsum_free_s2",
   "declared": "fsum_free_s2",
   "job": "sum",
   "label": "Add arrows",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": null,
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/fsum_free_s2.json",
   "weights": "library/parts/fsum_free_s2.pt"
  },
  {
   "id": "fsum_free_s3",
   "declared": "fsum_free_s3",
   "job": "sum",
   "label": "Add arrows",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": null,
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/fsum_free_s3.json",
   "weights": "library/parts/fsum_free_s3.pt"
  },
  {
   "id": "gap_eye_avg_s1",
   "declared": "gap_eye_avg_s1",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P"
    ],
    "out_slices": [
     1
    ],
    "loop": true,
    "fields": [
     "touch per column (radius felt at the hub, 0.8 exp(-dphi^2/2acc^2))"
    ],
    "outputs": [
     "column output o_i = arrow x of its P slice; the answer is the ring arrow (2/N) sum o_i (cos phi_i, sin phi_i)"
    ]
   },
   "bar": "closed loop: radii on 10 fresh frames as even as the hand pick (spider/gap_eval.py)",
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_eye_avg_s1.json",
   "weights": "library/parts/gap_eye_avg_s1.pt"
  },
  {
   "id": "gap_eye_avg_s2",
   "declared": "gap_eye_avg_s2",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P"
    ],
    "out_slices": [
     1
    ],
    "loop": true,
    "fields": [
     "touch per column (radius felt at the hub, 0.8 exp(-dphi^2/2acc^2))"
    ],
    "outputs": [
     "column output o_i = arrow x of its P slice; the answer is the ring arrow (2/N) sum o_i (cos phi_i, sin phi_i)"
    ]
   },
   "bar": "closed loop: radii on 10 fresh frames as even as the hand pick (spider/gap_eval.py)",
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_eye_avg_s2.json",
   "weights": "library/parts/gap_eye_avg_s2.pt"
  },
  {
   "id": "gap_eye_avg_s3",
   "declared": "gap_eye_avg_s3",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P"
    ],
    "out_slices": [
     1
    ],
    "loop": true,
    "fields": [
     "touch per column (radius felt at the hub, 0.8 exp(-dphi^2/2acc^2))"
    ],
    "outputs": [
     "column output o_i = arrow x of its P slice; the answer is the ring arrow (2/N) sum o_i (cos phi_i, sin phi_i)"
    ]
   },
   "bar": "closed loop: radii on 10 fresh frames as even as the hand pick (spider/gap_eval.py)",
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_eye_avg_s3.json",
   "weights": "library/parts/gap_eye_avg_s3.pt"
  },
  {
   "id": "gap_eyecos_avg_s1",
   "declared": "gap_eyecos_avg_s1",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P"
    ],
    "out_slices": [
     1
    ],
    "loop": true,
    "fields": [
     "touch per column (radius felt at the hub, 0.8 exp(-dphi^2/2acc^2))"
    ],
    "outputs": [
     "column output o_i = arrow x of its P slice; the answer is the ring arrow (2/N) sum o_i (cos phi_i, sin phi_i)"
    ]
   },
   "bar": "closed loop: radii on 10 fresh frames as even as the hand pick (spider/gap_eval.py)",
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_eyecos_avg_s1.json",
   "weights": "library/parts/gap_eyecos_avg_s1.pt"
  },
  {
   "id": "gap_v1_avg_s1",
   "declared": "gap_avg_s1",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": null,
   "bar": null,
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_v1_avg_s1.json",
   "weights": "library/parts/gap_v1_avg_s1.pt"
  },
  {
   "id": "gap_v1_avg_s2",
   "declared": "gap_avg_s2",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 2,
   "port": null,
   "bar": null,
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_v1_avg_s2.json",
   "weights": "library/parts/gap_v1_avg_s2.pt"
  },
  {
   "id": "gap_v1_avg_s3",
   "declared": "gap_avg_s3",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 3,
   "port": null,
   "bar": null,
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_v1_avg_s3.json",
   "weights": "library/parts/gap_v1_avg_s3.pt"
  },
  {
   "id": "gap_v2_avg_s1",
   "declared": "gap_avg_s1",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": null,
   "bar": null,
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_v2_avg_s1.json",
   "weights": "library/parts/gap_v2_avg_s1.pt"
  },
  {
   "id": "gap_v2_avg_s2",
   "declared": "gap_avg_s2",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 2,
   "port": null,
   "bar": null,
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_v2_avg_s2.json",
   "weights": "library/parts/gap_v2_avg_s2.pt"
  },
  {
   "id": "gap_v2_avg_s3",
   "declared": "gap_avg_s3",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 3,
   "port": null,
   "bar": null,
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_v2_avg_s3.json",
   "weights": "library/parts/gap_v2_avg_s3.pt"
  },
  {
   "id": "gap_v3_avg_s1",
   "declared": "gap_avg_s1",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": null,
   "bar": null,
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_v3_avg_s1.json",
   "weights": "library/parts/gap_v3_avg_s1.pt"
  },
  {
   "id": "gap_v3_avg_s2",
   "declared": "gap_avg_s2",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 2,
   "port": null,
   "bar": null,
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_v3_avg_s2.json",
   "weights": "library/parts/gap_v3_avg_s2.pt"
  },
  {
   "id": "gap_v3_avg_s3",
   "declared": "gap_avg_s3",
   "job": "gap",
   "label": "Find a gap by touch",
   "shelf": "senses",
   "status": "held",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 3,
   "port": null,
   "bar": null,
   "held": "failed its bar (LOG 2026-12-09 08:50): no single choice among near-equal gaps/peaks",
   "density": null,
   "metadata": "library/parts/gap_v3_avg_s3.json",
   "weights": "library/parts/gap_v3_avg_s3.pt"
  },
  {
   "id": "gate_flee_avg_s1",
   "declared": "gate_flee_avg_s1",
   "job": "gate_flee",
   "label": "Set the urge to flee",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_flee"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_flee_avg_s1.json",
   "weights": "library/parts/gate_flee_avg_s1.pt"
  },
  {
   "id": "gate_flee_avg_s2",
   "declared": "gate_flee_avg_s2",
   "job": "gate_flee",
   "label": "Set the urge to flee",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_flee"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_flee_avg_s2.json",
   "weights": "library/parts/gate_flee_avg_s2.pt"
  },
  {
   "id": "gate_flee_avg_s3",
   "declared": "gate_flee_avg_s3",
   "job": "gate_flee",
   "label": "Set the urge to flee",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_flee"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_flee_avg_s3.json",
   "weights": "library/parts/gate_flee_avg_s3.pt"
  },
  {
   "id": "gate_flee_avg_s4",
   "declared": "gate_flee_avg_s4",
   "job": "gate_flee",
   "label": "Set the urge to flee",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_flee"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_flee_avg_s4.json",
   "weights": "library/parts/gate_flee_avg_s4.pt"
  },
  {
   "id": "gate_flee_es_v2_s1",
   "declared": "gate_flee_es_v2_s1",
   "job": "gate_flee",
   "label": "Set the urge to flee",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_flee"
    ]
   },
   "bar": "board bar: more meadow points than today's blend at 1x, 2x and 3x on fresh worlds 9000-9255 (256 each)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "flee RMSE .45-.48 (school); board fails for seed 2",
     "1": "RMSE .03-.04; meadow 5.5-8.9",
     "2": "RMSE .05",
     "3": "RMSE .06"
    },
    "seeds": "4 seeds",
    "fix": "untried: field part"
   },
   "metadata": "library/parts/gate_flee_es_v2_s1.json",
   "weights": "library/parts/gate_flee_es_v2_s1.pt"
  },
  {
   "id": "gate_flee_es_v2_s2",
   "declared": "gate_flee_es_v2_s2",
   "job": "gate_flee",
   "label": "Set the urge to flee",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_flee"
    ]
   },
   "bar": "board bar: more meadow points than today's blend at 1x, 2x and 3x on fresh worlds 9000-9255 (256 each)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "flee RMSE .45-.48 (school); board fails for seed 2",
     "1": "RMSE .03-.04; meadow 5.5-8.9",
     "2": "RMSE .05",
     "3": "RMSE .06"
    },
    "seeds": "4 seeds",
    "fix": "untried: field part"
   },
   "metadata": "library/parts/gate_flee_es_v2_s2.json",
   "weights": "library/parts/gate_flee_es_v2_s2.pt"
  },
  {
   "id": "gate_flee_es_v2_s3",
   "declared": "gate_flee_es_v2_s3",
   "job": "gate_flee",
   "label": "Set the urge to flee",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_flee"
    ]
   },
   "bar": "board bar: more meadow points than today's blend at 1x, 2x and 3x on fresh worlds 9000-9255 (256 each)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "flee RMSE .45-.48 (school); board fails for seed 2",
     "1": "RMSE .03-.04; meadow 5.5-8.9",
     "2": "RMSE .05",
     "3": "RMSE .06"
    },
    "seeds": "4 seeds",
    "fix": "untried: field part"
   },
   "metadata": "library/parts/gate_flee_es_v2_s3.json",
   "weights": "library/parts/gate_flee_es_v2_s3.pt"
  },
  {
   "id": "gate_flee_es_v2_s4",
   "declared": "gate_flee_es_v2_s4",
   "job": "gate_flee",
   "label": "Set the urge to flee",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_flee"
    ]
   },
   "bar": "board bar: more meadow points than today's blend at 1x, 2x and 3x on fresh worlds 9000-9255 (256 each)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "flee RMSE .45-.48 (school); board fails for seed 2",
     "1": "RMSE .03-.04; meadow 5.5-8.9",
     "2": "RMSE .05",
     "3": "RMSE .06"
    },
    "seeds": "4 seeds",
    "fix": "untried: field part"
   },
   "metadata": "library/parts/gate_flee_es_v2_s4.json",
   "weights": "library/parts/gate_flee_es_v2_s4.pt"
  },
  {
   "id": "gate_flee_v2_avg_s1",
   "declared": "gate_flee_v2_avg_s1",
   "job": "gate_flee",
   "label": "Set the urge to flee",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_flee"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "flee RMSE .45-.48 (school); board fails for seed 2",
     "1": "RMSE .03-.04; meadow 5.5-8.9",
     "2": "RMSE .05",
     "3": "RMSE .06"
    },
    "seeds": "4 seeds",
    "fix": "untried: field part"
   },
   "metadata": "library/parts/gate_flee_v2_avg_s1.json",
   "weights": "library/parts/gate_flee_v2_avg_s1.pt"
  },
  {
   "id": "gate_flee_v2_avg_s2",
   "declared": "gate_flee_v2_avg_s2",
   "job": "gate_flee",
   "label": "Set the urge to flee",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_flee"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_flee_v2_avg_s2.json",
   "weights": "library/parts/gate_flee_v2_avg_s2.pt"
  },
  {
   "id": "gate_flee_v2_avg_s3",
   "declared": "gate_flee_v2_avg_s3",
   "job": "gate_flee",
   "label": "Set the urge to flee",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_flee"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_flee_v2_avg_s3.json",
   "weights": "library/parts/gate_flee_v2_avg_s3.pt"
  },
  {
   "id": "gate_flee_v2_avg_s4",
   "declared": "gate_flee_v2_avg_s4",
   "job": "gate_flee",
   "label": "Set the urge to flee",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_flee"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "flee RMSE .45-.48 (school); board fails for seed 2",
     "1": "RMSE .03-.04; meadow 5.5-8.9",
     "2": "RMSE .05",
     "3": "RMSE .06"
    },
    "seeds": "4 seeds",
    "fix": "untried: field part"
   },
   "metadata": "library/parts/gate_flee_v2_avg_s4.json",
   "weights": "library/parts/gate_flee_v2_avg_s4.pt"
  },
  {
   "id": "gate_rest_avg_s1",
   "declared": "gate_rest_avg_s1",
   "job": "gate_rest",
   "label": "Set the urge to rest",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_rest"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_rest_avg_s1.json",
   "weights": "library/parts/gate_rest_avg_s1.pt"
  },
  {
   "id": "gate_rest_avg_s2",
   "declared": "gate_rest_avg_s2",
   "job": "gate_rest",
   "label": "Set the urge to rest",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_rest"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_rest_avg_s2.json",
   "weights": "library/parts/gate_rest_avg_s2.pt"
  },
  {
   "id": "gate_rest_avg_s3",
   "declared": "gate_rest_avg_s3",
   "job": "gate_rest",
   "label": "Set the urge to rest",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_rest"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_rest_avg_s3.json",
   "weights": "library/parts/gate_rest_avg_s3.pt"
  },
  {
   "id": "gate_rest_avg_s4",
   "declared": "gate_rest_avg_s4",
   "job": "gate_rest",
   "label": "Set the urge to rest",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_rest"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_rest_avg_s4.json",
   "weights": "library/parts/gate_rest_avg_s4.pt"
  },
  {
   "id": "gate_rest_es_v2_s1",
   "declared": "gate_rest_es_v2_s1",
   "job": "gate_rest",
   "label": "Set the urge to rest",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_rest"
    ]
   },
   "bar": "board bar: more meadow points than today's blend at 1x, 2x and 3x on fresh worlds 9000-9255 (256 each)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "flee RMSE .45-.48 (school); board fails for seed 2",
     "1": "RMSE .03-.04; meadow 5.5-8.9",
     "2": "RMSE .05",
     "3": "RMSE .06"
    },
    "seeds": "4 seeds",
    "fix": "untried: field part"
   },
   "metadata": "library/parts/gate_rest_es_v2_s1.json",
   "weights": "library/parts/gate_rest_es_v2_s1.pt"
  },
  {
   "id": "gate_rest_es_v2_s2",
   "declared": "gate_rest_es_v2_s2",
   "job": "gate_rest",
   "label": "Set the urge to rest",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_rest"
    ]
   },
   "bar": "board bar: more meadow points than today's blend at 1x, 2x and 3x on fresh worlds 9000-9255 (256 each)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "flee RMSE .45-.48 (school); board fails for seed 2",
     "1": "RMSE .03-.04; meadow 5.5-8.9",
     "2": "RMSE .05",
     "3": "RMSE .06"
    },
    "seeds": "4 seeds",
    "fix": "untried: field part"
   },
   "metadata": "library/parts/gate_rest_es_v2_s2.json",
   "weights": "library/parts/gate_rest_es_v2_s2.pt"
  },
  {
   "id": "gate_rest_es_v2_s3",
   "declared": "gate_rest_es_v2_s3",
   "job": "gate_rest",
   "label": "Set the urge to rest",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_rest"
    ]
   },
   "bar": "board bar: more meadow points than today's blend at 1x, 2x and 3x on fresh worlds 9000-9255 (256 each)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "flee RMSE .45-.48 (school); board fails for seed 2",
     "1": "RMSE .03-.04; meadow 5.5-8.9",
     "2": "RMSE .05",
     "3": "RMSE .06"
    },
    "seeds": "4 seeds",
    "fix": "untried: field part"
   },
   "metadata": "library/parts/gate_rest_es_v2_s3.json",
   "weights": "library/parts/gate_rest_es_v2_s3.pt"
  },
  {
   "id": "gate_rest_es_v2_s4",
   "declared": "gate_rest_es_v2_s4",
   "job": "gate_rest",
   "label": "Set the urge to rest",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_rest"
    ]
   },
   "bar": "board bar: more meadow points than today's blend at 1x, 2x and 3x on fresh worlds 9000-9255 (256 each)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "flee RMSE .45-.48 (school); board fails for seed 2",
     "1": "RMSE .03-.04; meadow 5.5-8.9",
     "2": "RMSE .05",
     "3": "RMSE .06"
    },
    "seeds": "4 seeds",
    "fix": "untried: field part"
   },
   "metadata": "library/parts/gate_rest_es_v2_s4.json",
   "weights": "library/parts/gate_rest_es_v2_s4.pt"
  },
  {
   "id": "gate_rest_v2_avg_s1",
   "declared": "gate_rest_v2_avg_s1",
   "job": "gate_rest",
   "label": "Set the urge to rest",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_rest"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_rest_v2_avg_s1.json",
   "weights": "library/parts/gate_rest_v2_avg_s1.pt"
  },
  {
   "id": "gate_rest_v2_avg_s2",
   "declared": "gate_rest_v2_avg_s2",
   "job": "gate_rest",
   "label": "Set the urge to rest",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_rest"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_rest_v2_avg_s2.json",
   "weights": "library/parts/gate_rest_v2_avg_s2.pt"
  },
  {
   "id": "gate_rest_v2_avg_s3",
   "declared": "gate_rest_v2_avg_s3",
   "job": "gate_rest",
   "label": "Set the urge to rest",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_rest"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_rest_v2_avg_s3.json",
   "weights": "library/parts/gate_rest_v2_avg_s3.pt"
  },
  {
   "id": "gate_rest_v2_avg_s4",
   "declared": "gate_rest_v2_avg_s4",
   "job": "gate_rest",
   "label": "Set the urge to rest",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "g_rest"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/gate_rest_v2_avg_s4.json",
   "weights": "library/parts/gate_rest_v2_avg_s4.pt"
  },
  {
   "id": "gear_avg_s1",
   "declared": "gear_avg_s1",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s1.json",
   "weights": "library/parts/gear_avg_s1.pt"
  },
  {
   "id": "gear_avg_s1_b",
   "declared": "gear_avg_s1_b",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s1_b.json",
   "weights": "library/parts/gear_avg_s1_b.pt"
  },
  {
   "id": "gear_avg_s1_c",
   "declared": "gear_avg_s1_c",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s1_c.json",
   "weights": "library/parts/gear_avg_s1_c.pt"
  },
  {
   "id": "gear_avg_s1_d",
   "declared": "gear_avg_s1_d",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s1_d.json",
   "weights": "library/parts/gear_avg_s1_d.pt"
  },
  {
   "id": "gear_avg_s1_e",
   "declared": "gear_avg_s1_e",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s1_e.json",
   "weights": "library/parts/gear_avg_s1_e.pt"
  },
  {
   "id": "gear_avg_s1_f",
   "declared": "gear_avg_s1_f",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "12-09 FOLLOW-board retrain (LOG 2026-12-09 13:47): did not beat gear_avg_s1_r on fresh scenes on the leaky board",
   "density": null,
   "metadata": "library/parts/gear_avg_s1_f.json",
   "weights": "library/parts/gear_avg_s1_f.pt"
  },
  {
   "id": "gear_avg_s1_fa",
   "declared": "gear_avg_s1_fa",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "12-09 FOLLOW-board retrain (LOG 2026-12-09 13:47): did not beat gear_avg_s1_r on fresh scenes on the leaky board",
   "density": null,
   "metadata": "library/parts/gear_avg_s1_fa.json",
   "weights": "library/parts/gear_avg_s1_fa.pt"
  },
  {
   "id": "gear_avg_s1_r",
   "declared": "gear_avg_s1_r",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "in the board: beats the hand back-up rule in crevice and wedge on fresh starts (24 each); label accuracy >= .80 (missed by every seed)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "label acc .58-.69",
     "1": ".72-.79",
     "2": ".69-.77 (crevice 15/24 vs 21/24 at 1x)",
     "3": ".71-.75"
    },
    "seeds": "2 ready seeds of 8",
    "fix": "board at 2x-3x weaker than 1x (crevice 15 vs 21 of 24); 0.5x board untested"
   },
   "metadata": "library/parts/gear_avg_s1_r.json",
   "weights": "library/parts/gear_avg_s1_r.pt"
  },
  {
   "id": "gear_avg_s1_r_ta",
   "declared": "gear_avg_s1_r_ta",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "12-09 FOLLOW-board retrain (LOG 2026-12-09 13:47): did not beat gear_avg_s1_r on fresh scenes on the leaky board",
   "density": null,
   "metadata": "library/parts/gear_avg_s1_r_ta.json",
   "weights": "library/parts/gear_avg_s1_r_ta.pt"
  },
  {
   "id": "gear_avg_s1_r_tf",
   "declared": "gear_avg_s1_r_tf",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "12-09 FOLLOW-board retrain (LOG 2026-12-09 13:47): did not beat gear_avg_s1_r on fresh scenes on the leaky board",
   "density": null,
   "metadata": "library/parts/gear_avg_s1_r_tf.json",
   "weights": "library/parts/gear_avg_s1_r_tf.pt"
  },
  {
   "id": "gear_avg_s2",
   "declared": "gear_avg_s2",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s2.json",
   "weights": "library/parts/gear_avg_s2.pt"
  },
  {
   "id": "gear_avg_s2_c",
   "declared": "gear_avg_s2_c",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s2_c.json",
   "weights": "library/parts/gear_avg_s2_c.pt"
  },
  {
   "id": "gear_avg_s2_d",
   "declared": "gear_avg_s2_d",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s2_d.json",
   "weights": "library/parts/gear_avg_s2_d.pt"
  },
  {
   "id": "gear_avg_s2_e",
   "declared": "gear_avg_s2_e",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s2_e.json",
   "weights": "library/parts/gear_avg_s2_e.pt"
  },
  {
   "id": "gear_avg_s2_f",
   "declared": "gear_avg_s2_f",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "12-09 FOLLOW-board retrain (LOG 2026-12-09 13:47): did not beat gear_avg_s1_r on fresh scenes on the leaky board",
   "density": null,
   "metadata": "library/parts/gear_avg_s2_f.json",
   "weights": "library/parts/gear_avg_s2_f.pt"
  },
  {
   "id": "gear_avg_s2_fa",
   "declared": "gear_avg_s2_fa",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "12-09 FOLLOW-board retrain (LOG 2026-12-09 13:47): did not beat gear_avg_s1_r on fresh scenes on the leaky board",
   "density": null,
   "metadata": "library/parts/gear_avg_s2_fa.json",
   "weights": "library/parts/gear_avg_s2_fa.pt"
  },
  {
   "id": "gear_avg_s2_r",
   "declared": "gear_avg_s2_r",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "in the board: beats the hand back-up rule in crevice and wedge on fresh starts (24 each); label accuracy >= .80 (missed by every seed)",
   "held": "latches into reverse or loses to the hand rule in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s2_r.json",
   "weights": "library/parts/gear_avg_s2_r.pt"
  },
  {
   "id": "gear_avg_s2_r_ta",
   "declared": "gear_avg_s2_r_ta",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "12-09 FOLLOW-board retrain (LOG 2026-12-09 13:47): did not beat gear_avg_s1_r on fresh scenes on the leaky board",
   "density": null,
   "metadata": "library/parts/gear_avg_s2_r_ta.json",
   "weights": "library/parts/gear_avg_s2_r_ta.pt"
  },
  {
   "id": "gear_avg_s2_r_tf",
   "declared": "gear_avg_s2_r_tf",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "12-09 FOLLOW-board retrain (LOG 2026-12-09 13:47): did not beat gear_avg_s1_r on fresh scenes on the leaky board",
   "density": null,
   "metadata": "library/parts/gear_avg_s2_r_tf.json",
   "weights": "library/parts/gear_avg_s2_r_tf.pt"
  },
  {
   "id": "gear_avg_s3",
   "declared": "gear_avg_s3",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s3.json",
   "weights": "library/parts/gear_avg_s3.pt"
  },
  {
   "id": "gear_avg_s3_c",
   "declared": "gear_avg_s3_c",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s3_c.json",
   "weights": "library/parts/gear_avg_s3_c.pt"
  },
  {
   "id": "gear_avg_s3_d",
   "declared": "gear_avg_s3_d",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s3_d.json",
   "weights": "library/parts/gear_avg_s3_d.pt"
  },
  {
   "id": "gear_avg_s3_e",
   "declared": "gear_avg_s3_e",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s3_e.json",
   "weights": "library/parts/gear_avg_s3_e.pt"
  },
  {
   "id": "gear_avg_s3_f",
   "declared": "gear_avg_s3_f",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "12-09 FOLLOW-board retrain (LOG 2026-12-09 13:47): did not beat gear_avg_s1_r on fresh scenes on the leaky board",
   "density": null,
   "metadata": "library/parts/gear_avg_s3_f.json",
   "weights": "library/parts/gear_avg_s3_f.pt"
  },
  {
   "id": "gear_avg_s3_fa",
   "declared": "gear_avg_s3_fa",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "12-09 FOLLOW-board retrain (LOG 2026-12-09 13:47): did not beat gear_avg_s1_r on fresh scenes on the leaky board",
   "density": null,
   "metadata": "library/parts/gear_avg_s3_fa.json",
   "weights": "library/parts/gear_avg_s3_fa.pt"
  },
  {
   "id": "gear_avg_s3_r",
   "declared": "gear_avg_s3_r",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "in the board: beats the hand back-up rule in crevice and wedge on fresh starts (24 each); label accuracy >= .80 (missed by every seed)",
   "held": "latches into reverse or loses to the hand rule in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s3_r.json",
   "weights": "library/parts/gear_avg_s3_r.pt"
  },
  {
   "id": "gear_avg_s4_d",
   "declared": "gear_avg_s4_d",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s4_d.json",
   "weights": "library/parts/gear_avg_s4_d.pt"
  },
  {
   "id": "gear_avg_s4_e",
   "declared": "gear_avg_s4_e",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, 0)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "earlier school version (no ruler); latches or over-reverses in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s4_e.json",
   "weights": "library/parts/gear_avg_s4_e.pt"
  },
  {
   "id": "gear_avg_s4_f",
   "declared": "gear_avg_s4_f",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "12-09 FOLLOW-board retrain (LOG 2026-12-09 13:47): did not beat gear_avg_s1_r on fresh scenes on the leaky board",
   "density": null,
   "metadata": "library/parts/gear_avg_s4_f.json",
   "weights": "library/parts/gear_avg_s4_f.pt"
  },
  {
   "id": "gear_avg_s4_fa",
   "declared": "gear_avg_s4_fa",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "gear sign right on >= 80% of held-out decisive labels (options differ by > 1 s) at 1x",
   "held": "12-09 FOLLOW-board retrain (LOG 2026-12-09 13:47): did not beat gear_avg_s1_r on fresh scenes on the leaky board",
   "density": null,
   "metadata": "library/parts/gear_avg_s4_fa.json",
   "weights": "library/parts/gear_avg_s4_fa.pt"
  },
  {
   "id": "gear_avg_s4_r",
   "declared": "gear_avg_s4_r",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "in the board: beats the hand back-up rule in crevice and wedge on fresh starts (24 each); label accuracy >= .80 (missed by every seed)",
   "held": "latches into reverse or loses to the hand rule in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s4_r.json",
   "weights": "library/parts/gear_avg_s4_r.pt"
  },
  {
   "id": "gear_avg_s5_r",
   "declared": "gear_avg_s5_r",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 5,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "in the board: beats the hand back-up rule in crevice and wedge on fresh starts (24 each); label accuracy >= .80 (missed by every seed)",
   "held": "latches into reverse or loses to the hand rule in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s5_r.json",
   "weights": "library/parts/gear_avg_s5_r.pt"
  },
  {
   "id": "gear_avg_s6_r",
   "declared": "gear_avg_s6_r",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 6,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "in the board: beats the hand back-up rule in crevice and wedge on fresh starts (24 each); label accuracy >= .80 (missed by every seed)",
   "held": "latches into reverse or loses to the hand rule in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s6_r.json",
   "weights": "library/parts/gear_avg_s6_r.pt"
  },
  {
   "id": "gear_avg_s7_r",
   "declared": "gear_avg_s7_r",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 7,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "in the board: beats the hand back-up rule in crevice and wedge on fresh starts (24 each); label accuracy >= .80 (missed by every seed)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "label acc .58-.69",
     "1": ".72-.79",
     "2": ".69-.77 (crevice 15/24 vs 21/24 at 1x)",
     "3": ".71-.75"
    },
    "seeds": "2 ready seeds of 8",
    "fix": "board at 2x-3x weaker than 1x (crevice 15 vs 21 of 24); 0.5x board untested"
   },
   "metadata": "library/parts/gear_avg_s7_r.json",
   "weights": "library/parts/gear_avg_s7_r.pt"
  },
  {
   "id": "gear_avg_s8_r",
   "declared": "gear_avg_s8_r",
   "job": "gear",
   "label": "Choose forward or reverse",
   "shelf": "navigation",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 8,
   "port": {
    "slots": [
     "F",
     "F",
     "P",
     "P",
     "F",
     "F"
    ],
    "out_slices": [
     2,
     3
    ],
    "fields": [
     "eyes (eL-eR, eL+eR)",
     "steer want (s, ruler: mean arrow of the distance-clocked relay chain)",
     "feelers (fl-fr, max)",
     "body (turn rate/2, forward speed/2 m/s smoothed 0.5 s)"
    ],
    "outputs": [
     "gear (sign: >= 0 forward, < 0 backward)",
     "back-steer scale k = clip((x+1)/2, 0, 1)"
    ],
    "pair": "mirror pair, even outputs: (g(f) + g(mirror f)) / 2"
   },
   "bar": "in the board: beats the hand back-up rule in crevice and wedge on fresh starts (24 each); label accuracy >= .80 (missed by every seed)",
   "held": "latches into reverse or loses to the hand rule in the board (log 2026-12-09 reverse results)",
   "density": null,
   "metadata": "library/parts/gear_avg_s8_r.json",
   "weights": "library/parts/gear_avg_s8_r.pt"
  },
  {
   "id": "habit_links_s1",
   "declared": "habit_links_s1",
   "job": "habituation",
   "label": "Adapt to repeated contact",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring + link rule",
   "field": false,
   "seed": 1,
   "port": {
    "reads": "2 sensor channels per column",
    "writes": "startle bump, falling with repeats of the same (kind, place), recovering in ~55 ticks"
   },
   "bar": "probe: 10th <= .35, other kind >= .7, other place >= .7, after rest >= .6",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "in the pooled probe",
     "1": "10th touch .16-.19 of first",
     "2": "pooled",
     "3": "pooled"
    },
    "seeds": "3 seeds, 24 runs per setting, N 12/16/24 x 0.5-3x pooled"
   },
   "metadata": "library/parts/habit_links_s1.json",
   "weights": "library/parts/habit_links_s1.pt"
  },
  {
   "id": "habit_links_s2",
   "declared": "habit_links_s2",
   "job": "habituation",
   "label": "Adapt to repeated contact",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring + link rule",
   "field": false,
   "seed": 2,
   "port": {
    "reads": "2 sensor channels per column",
    "writes": "startle bump, falling with repeats of the same (kind, place), recovering in ~55 ticks"
   },
   "bar": "probe: 10th <= .35, other kind >= .7, other place >= .7, after rest >= .6",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "in the pooled probe",
     "1": "10th touch .16-.19 of first",
     "2": "pooled",
     "3": "pooled"
    },
    "seeds": "3 seeds, 24 runs per setting, N 12/16/24 x 0.5-3x pooled"
   },
   "metadata": "library/parts/habit_links_s2.json",
   "weights": "library/parts/habit_links_s2.pt"
  },
  {
   "id": "habit_links_s3",
   "declared": "habit_links_s3",
   "job": "habituation",
   "label": "Adapt to repeated contact",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring + link rule",
   "field": false,
   "seed": 3,
   "port": {
    "reads": "2 sensor channels per column",
    "writes": "startle bump, falling with repeats of the same (kind, place), recovering in ~55 ticks"
   },
   "bar": "probe: 10th <= .35, other kind >= .7, other place >= .7, after rest >= .6",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "in the pooled probe",
     "1": "10th touch .16-.19 of first",
     "2": "pooled",
     "3": "pooled"
    },
    "seeds": "3 seeds, 24 runs per setting, N 12/16/24 x 0.5-3x pooled"
   },
   "metadata": "library/parts/habit_links_s3.json",
   "weights": "library/parts/habit_links_s3.pt"
  },
  {
   "id": "habit_startle_s1",
   "declared": "habit_startle_s1",
   "job": "startle (report any touch)",
   "label": "Startle at a touch",
   "shelf": "reflexes",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "ring of N columns of one untyped part (neurons/typed.TypedRing, KI=0)",
    "reads": "2 sensor channels per column (two kinds of touch)",
    "writes": "per column a read-out: a bump at the touch, height 1"
   },
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "in the pooled probe",
     "1": "10th touch .16-.19 of first",
     "2": "pooled",
     "3": "pooled"
    },
    "seeds": "3 seeds, 24 runs per setting, N 12/16/24 x 0.5-3x pooled"
   },
   "metadata": "library/parts/habit_startle_s1.json",
   "weights": "library/parts/habit_startle_s1.pt"
  },
  {
   "id": "habit_startle_s2",
   "declared": "habit_startle_s2",
   "job": "startle (report any touch)",
   "label": "Startle at a touch",
   "shelf": "reflexes",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "ring of N columns of one untyped part (neurons/typed.TypedRing, KI=0)",
    "reads": "2 sensor channels per column (two kinds of touch)",
    "writes": "per column a read-out: a bump at the touch, height 1"
   },
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "in the pooled probe",
     "1": "10th touch .16-.19 of first",
     "2": "pooled",
     "3": "pooled"
    },
    "seeds": "3 seeds, 24 runs per setting, N 12/16/24 x 0.5-3x pooled"
   },
   "metadata": "library/parts/habit_startle_s2.json",
   "weights": "library/parts/habit_startle_s2.pt"
  },
  {
   "id": "habit_startle_s3",
   "declared": "habit_startle_s3",
   "job": "startle (report any touch)",
   "label": "Startle at a touch",
   "shelf": "reflexes",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring",
   "field": false,
   "seed": 3,
   "port": {
    "layout": "ring of N columns of one untyped part (neurons/typed.TypedRing, KI=0)",
    "reads": "2 sensor channels per column (two kinds of touch)",
    "writes": "per column a read-out: a bump at the touch, height 1"
   },
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "in the pooled probe",
     "1": "10th touch .16-.19 of first",
     "2": "pooled",
     "3": "pooled"
    },
    "seeds": "3 seeds, 24 runs per setting, N 12/16/24 x 0.5-3x pooled"
   },
   "metadata": "library/parts/habit_startle_s3.json",
   "weights": "library/parts/habit_startle_s3.pt"
  },
  {
   "id": "habit_world_t300_cb6_s1",
   "declared": "habit_world_t300_cb6_s1",
   "job": "habituation schooled by consequences (twigs ~300 ticks, bite 6x startle)",
   "label": "Learn from infrequent contact",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring + link rule",
   "field": false,
   "seed": 1,
   "port": null,
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "cost within .01 of 1x (bitten more)",
     "1": "home cost",
     "2": "",
     "3": "cost within .01 of 1x"
    },
    "seeds": "3 seeds per world"
   },
   "metadata": "library/parts/habit_world_t300_cb6_s1.json",
   "weights": "library/parts/habit_world_t300_cb6_s1.pt"
  },
  {
   "id": "habit_world_t300_cb6_s2",
   "declared": "habit_world_t300_cb6_s2",
   "job": "habituation schooled by consequences (twigs ~300 ticks, bite 6x startle)",
   "label": "Learn from infrequent contact",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring + link rule",
   "field": false,
   "seed": 2,
   "port": null,
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "cost within .01 of 1x (bitten more)",
     "1": "home cost",
     "2": "",
     "3": "cost within .01 of 1x"
    },
    "seeds": "3 seeds per world"
   },
   "metadata": "library/parts/habit_world_t300_cb6_s2.json",
   "weights": "library/parts/habit_world_t300_cb6_s2.pt"
  },
  {
   "id": "habit_world_t300_cb6_s3",
   "declared": "habit_world_t300_cb6_s3",
   "job": "habituation schooled by consequences (twigs ~300 ticks, bite 6x startle)",
   "label": "Learn from infrequent contact",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring + link rule",
   "field": false,
   "seed": 3,
   "port": null,
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "cost within .01 of 1x (bitten more)",
     "1": "home cost",
     "2": "",
     "3": "cost within .01 of 1x"
    },
    "seeds": "3 seeds per world"
   },
   "metadata": "library/parts/habit_world_t300_cb6_s3.json",
   "weights": "library/parts/habit_world_t300_cb6_s3.pt"
  },
  {
   "id": "habit_world_t30_cb6_s1",
   "declared": "habit_world_t30_cb6_s1",
   "job": "habituation schooled by consequences (twigs ~30 ticks, bite 6x startle)",
   "label": "Learn from frequent contact",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring + link rule",
   "field": false,
   "seed": 1,
   "port": null,
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "cost within .01 of 1x (bitten more)",
     "1": "home cost",
     "2": "",
     "3": "cost within .01 of 1x"
    },
    "seeds": "3 seeds per world"
   },
   "metadata": "library/parts/habit_world_t30_cb6_s1.json",
   "weights": "library/parts/habit_world_t30_cb6_s1.pt"
  },
  {
   "id": "habit_world_t30_cb6_s2",
   "declared": "habit_world_t30_cb6_s2",
   "job": "habituation schooled by consequences (twigs ~30 ticks, bite 6x startle)",
   "label": "Learn from frequent contact",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring + link rule",
   "field": false,
   "seed": 2,
   "port": null,
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "cost within .01 of 1x (bitten more)",
     "1": "home cost",
     "2": "",
     "3": "cost within .01 of 1x"
    },
    "seeds": "3 seeds per world"
   },
   "metadata": "library/parts/habit_world_t30_cb6_s2.json",
   "weights": "library/parts/habit_world_t30_cb6_s2.pt"
  },
  {
   "id": "habit_world_t30_cb6_s3",
   "declared": "habit_world_t30_cb6_s3",
   "job": "habituation schooled by consequences (twigs ~30 ticks, bite 6x startle)",
   "label": "Learn from frequent contact",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "ring + link rule",
   "field": false,
   "seed": 3,
   "port": null,
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "cost within .01 of 1x (bitten more)",
     "1": "home cost",
     "2": "",
     "3": "cost within .01 of 1x"
    },
    "seeds": "3 seeds per world"
   },
   "metadata": "library/parts/habit_world_t30_cb6_s3.json",
   "weights": "library/parts/habit_world_t30_cb6_s3.pt"
  },
  {
   "id": "hive_branch_s11",
   "declared": "hive_branch_s11",
   "job": "branch",
   "label": "Select one of two bits",
   "shelf": "computation",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "radial",
   "field": false,
   "seed": 11,
   "port": "reply, left, right signed bits to sign after one pass",
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "0 errors in 800 local cases per seed",
     "1": "0 errors in 800 local cases per seed",
     "1.5": "0 errors in 800 local cases per seed",
     "2": "0 errors in 800 local cases per seed",
     "3": "0 errors in 800 local cases per seed"
    },
    "seeds": "11, 29, 47"
   },
   "metadata": "library/parts/hive_branch_s11.json",
   "weights": "library/parts/hive_branch_s11.pt"
  },
  {
   "id": "hive_branch_s29",
   "declared": "hive_branch_s29",
   "job": "branch",
   "label": "Select one of two bits",
   "shelf": "computation",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "radial",
   "field": false,
   "seed": 29,
   "port": "reply, left, right signed bits to sign after one pass",
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "0 errors in 800 local cases per seed",
     "1": "0 errors in 800 local cases per seed",
     "1.5": "0 errors in 800 local cases per seed",
     "2": "0 errors in 800 local cases per seed",
     "3": "0 errors in 800 local cases per seed"
    },
    "seeds": "11, 29, 47"
   },
   "metadata": "library/parts/hive_branch_s29.json",
   "weights": "library/parts/hive_branch_s29.pt"
  },
  {
   "id": "hive_branch_s47",
   "declared": "hive_branch_s47",
   "job": "branch",
   "label": "Select one of two bits",
   "shelf": "computation",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "radial",
   "field": false,
   "seed": 47,
   "port": "reply, left, right signed bits to sign after one pass",
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "0 errors in 800 local cases per seed",
     "1": "0 errors in 800 local cases per seed",
     "1.5": "0 errors in 800 local cases per seed",
     "2": "0 errors in 800 local cases per seed",
     "3": "0 errors in 800 local cases per seed"
    },
    "seeds": "11, 29, 47"
   },
   "metadata": "library/parts/hive_branch_s47.json",
   "weights": "library/parts/hive_branch_s47.pt"
  },
  {
   "id": "hive_raw_s11",
   "declared": "hive_raw_s11",
   "job": "raw",
   "label": "Decode a byte and advance the scanner",
   "shelf": "computation",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "radial",
   "field": false,
   "seed": 11,
   "port": "ASCII byte and prior phase to next phase and tape pulse",
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "0 errors in 6080 local cases per seed",
     "1": "0 errors in 6080 local cases per seed",
     "1.5": "0 errors in 6080 local cases per seed",
     "2": "0 errors in 6080 local cases per seed",
     "3": "0 errors in 6080 local cases per seed"
    },
    "seeds": "11, 29, 47"
   },
   "metadata": "library/parts/hive_raw_s11.json",
   "weights": "library/parts/hive_raw_s11.pt"
  },
  {
   "id": "hive_raw_s29",
   "declared": "hive_raw_s29",
   "job": "raw",
   "label": "Decode a byte and advance the scanner",
   "shelf": "computation",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "radial",
   "field": false,
   "seed": 29,
   "port": "ASCII byte and prior phase to next phase and tape pulse",
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "0 errors in 6080 local cases per seed",
     "1": "0 errors in 6080 local cases per seed",
     "1.5": "0 errors in 6080 local cases per seed",
     "2": "0 errors in 6080 local cases per seed",
     "3": "0 errors in 6080 local cases per seed"
    },
    "seeds": "11, 29, 47"
   },
   "metadata": "library/parts/hive_raw_s29.json",
   "weights": "library/parts/hive_raw_s29.pt"
  },
  {
   "id": "hive_raw_s47",
   "declared": "hive_raw_s47",
   "job": "raw",
   "label": "Decode a byte and advance the scanner",
   "shelf": "computation",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "radial",
   "field": false,
   "seed": 47,
   "port": "ASCII byte and prior phase to next phase and tape pulse",
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "0 errors in 6080 local cases per seed",
     "1": "0 errors in 6080 local cases per seed",
     "1.5": "0 errors in 6080 local cases per seed",
     "2": "0 errors in 6080 local cases per seed",
     "3": "0 errors in 6080 local cases per seed"
    },
    "seeds": "11, 29, 47"
   },
   "metadata": "library/parts/hive_raw_s47.json",
   "weights": "library/parts/hive_raw_s47.pt"
  },
  {
   "id": "hive_reader_s11",
   "declared": "hive_reader_s11",
   "job": "reader",
   "label": "Accumulate bit agreement",
   "shelf": "computation",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "radial",
   "field": false,
   "seed": 11,
   "port": "prior agreement, row bit, query bit -> sign. Reset to one per request",
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "0 errors in 800 local cases per seed",
     "1": "0 errors in 800 local cases per seed",
     "1.5": "0 errors in 800 local cases per seed",
     "2": "0 errors in 800 local cases per seed",
     "3": "0 errors in 800 local cases per seed"
    },
    "seeds": "11, 29, 47"
   },
   "metadata": "library/parts/hive_reader_s11.json",
   "weights": "library/parts/hive_reader_s11.pt"
  },
  {
   "id": "hive_reader_s29",
   "declared": "hive_reader_s29",
   "job": "reader",
   "label": "Accumulate bit agreement",
   "shelf": "computation",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "radial",
   "field": false,
   "seed": 29,
   "port": "prior agreement, row bit, query bit -> sign. Reset to one per request",
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "0 errors in 800 local cases per seed",
     "1": "0 errors in 800 local cases per seed",
     "1.5": "0 errors in 800 local cases per seed",
     "2": "0 errors in 800 local cases per seed",
     "3": "0 errors in 800 local cases per seed"
    },
    "seeds": "11, 29, 47"
   },
   "metadata": "library/parts/hive_reader_s29.json",
   "weights": "library/parts/hive_reader_s29.pt"
  },
  {
   "id": "hive_reader_s47",
   "declared": "hive_reader_s47",
   "job": "reader",
   "label": "Accumulate bit agreement",
   "shelf": "computation",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "radial",
   "field": false,
   "seed": 47,
   "port": "prior agreement, row bit, query bit -> sign. Reset to one per request",
   "bar": null,
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": "0 errors in 800 local cases per seed",
     "1": "0 errors in 800 local cases per seed",
     "1.5": "0 errors in 800 local cases per seed",
     "2": "0 errors in 800 local cases per seed",
     "3": "0 errors in 800 local cases per seed"
    },
    "seeds": "11, 29, 47"
   },
   "metadata": "library/parts/hive_reader_s47.json",
   "weights": "library/parts/hive_reader_s47.pt"
  },
  {
   "id": "hold_d97_avg_s1",
   "declared": "hold_d97_avg_s1",
   "job": "hold",
   "label": "Hold a fading signal",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(strength, 0)"
    ],
    "outputs": [
     "held strength"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": null,
   "metadata": "library/parts/hold_d97_avg_s1.json",
   "weights": "library/parts/hold_d97_avg_s1.pt"
  },
  {
   "id": "hold_d97_avg_s2",
   "declared": "hold_d97_avg_s2",
   "job": "hold",
   "label": "Hold a fading signal",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(strength, 0)"
    ],
    "outputs": [
     "held strength"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".27 RMSE",
     "1": ".087",
     "2": ".087",
     "3": ".088"
    },
    "seeds": "per-part metadata",
    "fix": "hold_d97_field_s1-3 (12-12) hold 0.5x: .089-.094"
   },
   "metadata": "library/parts/hold_d97_avg_s2.json",
   "weights": "library/parts/hold_d97_avg_s2.pt"
  },
  {
   "id": "hold_d97_avg_s3",
   "declared": "hold_d97_avg_s3",
   "job": "hold",
   "label": "Hold a fading signal",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(strength, 0)"
    ],
    "outputs": [
     "held strength"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".27 RMSE",
     "1": ".087",
     "2": ".087",
     "3": ".088"
    },
    "seeds": "per-part metadata",
    "fix": "hold_d97_field_s1-3 (12-12) hold 0.5x: .089-.094"
   },
   "metadata": "library/parts/hold_d97_avg_s3.json",
   "weights": "library/parts/hold_d97_avg_s3.pt"
  },
  {
   "id": "hold_d97_field_s1",
   "declared": "hold_d97_field_s1",
   "job": "hold",
   "label": "Hold a fading signal",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(strength, 0)"
    ],
    "outputs": [
     "held strength"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".089-.094 RMSE (shelf .27)",
     "1": ".074-.098",
     "2": ".075-.086",
     "3": ".072-.083"
    },
    "seeds": "3 seeds x 2 unseen clouds per density"
   },
   "metadata": "library/parts/hold_d97_field_s1.json",
   "weights": "library/parts/hold_d97_field_s1.pt"
  },
  {
   "id": "hold_d97_field_s2",
   "declared": "hold_d97_field_s2",
   "job": "hold",
   "label": "Hold a fading signal",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(strength, 0)"
    ],
    "outputs": [
     "held strength"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".089-.094 RMSE (shelf .27)",
     "1": ".074-.098",
     "2": ".075-.086",
     "3": ".072-.083"
    },
    "seeds": "3 seeds x 2 unseen clouds per density"
   },
   "metadata": "library/parts/hold_d97_field_s2.json",
   "weights": "library/parts/hold_d97_field_s2.pt"
  },
  {
   "id": "hold_d97_field_s3",
   "declared": "hold_d97_field_s3",
   "job": "hold",
   "label": "Hold a fading signal",
   "shelf": "memory",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(strength, 0)"
    ],
    "outputs": [
     "held strength"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".089-.094 RMSE (shelf .27)",
     "1": ".074-.098",
     "2": ".075-.086",
     "3": ".072-.083"
    },
    "seeds": "3 seeds x 2 unseen clouds per density"
   },
   "metadata": "library/parts/hold_d97_field_s3.json",
   "weights": "library/parts/hold_d97_field_s3.pt"
  },
  {
   "id": "keep_avg_s1",
   "declared": "keep_avg_s1",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "2/10 good webs at 1x, under the bar",
   "density": null,
   "metadata": "library/parts/keep_avg_s1.json",
   "weights": "library/parts/keep_avg_s1.pt"
  },
  {
   "id": "keep_avg_s2",
   "declared": "keep_avg_s2",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "8/10 good webs at 1x, under the bar",
   "density": null,
   "metadata": "library/parts/keep_avg_s2.json",
   "weights": "library/parts/keep_avg_s2.pt"
  },
  {
   "id": "keep_avg_s3",
   "declared": "keep_avg_s3",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "2/10 good webs at 1x, under the bar",
   "density": null,
   "metadata": "library/parts/keep_avg_s3.json",
   "weights": "library/parts/keep_avg_s3.pt"
  },
  {
   "id": "keep_big_avg_s1",
   "declared": "keep_big_avg_s1",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "P",
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "6/10 good webs at 1x, under the bar",
   "density": null,
   "metadata": "library/parts/keep_big_avg_s1.json",
   "weights": "library/parts/keep_big_avg_s1.pt"
  },
  {
   "id": "keep_big_avg_s2",
   "declared": "keep_big_avg_s2",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "P",
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "2/10 good webs at 1x, under the bar",
   "density": null,
   "metadata": "library/parts/keep_big_avg_s2.json",
   "weights": "library/parts/keep_big_avg_s2.pt"
  },
  {
   "id": "keep_c13_avg_s1",
   "declared": "keep_c13_avg_s1",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "2/10 good webs at 1x, under the bar",
   "density": null,
   "metadata": "library/parts/keep_c13_avg_s1.json",
   "weights": "library/parts/keep_c13_avg_s1.pt"
  },
  {
   "id": "keep_c13_avg_s2",
   "declared": "keep_c13_avg_s2",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "8/10 good webs at 1x, under the bar",
   "density": null,
   "metadata": "library/parts/keep_c13_avg_s2.json",
   "weights": "library/parts/keep_c13_avg_s2.pt"
  },
  {
   "id": "keep_c13_avg_s3",
   "declared": "keep_c13_avg_s3",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": "3/10 good webs",
     "1": "10/10",
     "2": "9/10",
     "3": "7/10"
    },
    "seeds": "1 ready seed; 10 fresh frames",
    "fix": "untried: field part"
   },
   "metadata": "library/parts/keep_c13_avg_s3.json",
   "weights": "library/parts/keep_c13_avg_s3.pt"
  },
  {
   "id": "keep_sum_s1",
   "declared": "keep_sum_s1",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "summed-links control arm (breaks the averaging rule); kept for the comparison, not for boards",
   "density": null,
   "metadata": "library/parts/keep_sum_s1.json",
   "weights": "library/parts/keep_sum_s1.pt"
  },
  {
   "id": "keep_sum_s2",
   "declared": "keep_sum_s2",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "summed-links control arm (breaks the averaging rule); kept for the comparison, not for boards",
   "density": null,
   "metadata": "library/parts/keep_sum_s2.json",
   "weights": "library/parts/keep_sum_s2.pt"
  },
  {
   "id": "keep_v2_avg_s1",
   "declared": "keep_v2_avg_s1",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "1/10 good webs at 1x, under the bar",
   "density": null,
   "metadata": "library/parts/keep_v2_avg_s1.json",
   "weights": "library/parts/keep_v2_avg_s1.pt"
  },
  {
   "id": "keep_v2_avg_s2",
   "declared": "keep_v2_avg_s2",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "5/10 good webs at 1x, under the bar",
   "density": null,
   "metadata": "library/parts/keep_v2_avg_s2.json",
   "weights": "library/parts/keep_v2_avg_s2.pt"
  },
  {
   "id": "keep_v2_avg_s3",
   "declared": "keep_v2_avg_s3",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "2/10 good webs at 1x, under the bar",
   "density": null,
   "metadata": "library/parts/keep_v2_avg_s3.json",
   "weights": "library/parts/keep_v2_avg_s3.pt"
  },
  {
   "id": "keep_v2_avg_s4",
   "declared": "keep_v2_avg_s4",
   "job": "keep",
   "label": "Keep clear of a thread",
   "shelf": "reflexes",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(side feeler, front-right feeler), touch = 1 - distance / 1.2 m"
    ],
    "outputs": [
     "steer (s > 0 = left, away from the thread)"
    ]
   },
   "bar": "closed loop: >= 9 of 10 good webs at density 1 on fresh frames 500-509 (>= 4 laps, no crossing, every spacing >= 0.2 m); spider/keep_eval.py + keep_summary.py",
   "held": "1/10 good webs at 1x, under the bar",
   "density": null,
   "metadata": "library/parts/keep_v2_avg_s4.json",
   "weights": "library/parts/keep_v2_avg_s4.pt"
  },
  {
   "id": "leg_avg_s1",
   "declared": "leg_avg_s1",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_avg_s1.json",
   "weights": "library/parts/leg_avg_s1.pt"
  },
  {
   "id": "leg_avg_s2",
   "declared": "leg_avg_s2",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_avg_s2.json",
   "weights": "library/parts/leg_avg_s2.pt"
  },
  {
   "id": "leg_avg_s3",
   "declared": "leg_avg_s3",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_avg_s3.json",
   "weights": "library/parts/leg_avg_s3.pt"
  },
  {
   "id": "leg_avg_s4",
   "declared": "leg_avg_s4",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_avg_s4.json",
   "weights": "library/parts/leg_avg_s4.pt"
  },
  {
   "id": "leg_avg_s5",
   "declared": "leg_avg_s5",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 5,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_avg_s5.json",
   "weights": "library/parts/leg_avg_s5.pt"
  },
  {
   "id": "leg_avg_s6",
   "declared": "leg_avg_s6",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 6,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_avg_s6.json",
   "weights": "library/parts/leg_avg_s6.pt"
  },
  {
   "id": "leg_field_arc_init_s4",
   "declared": "leg_field_arc_init_s4",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_arc_init_s4.json",
   "weights": "library/parts/leg_field_arc_init_s4.pt"
  },
  {
   "id": "leg_field_arc_s1",
   "declared": "leg_field_arc_s1",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_arc_s1.json",
   "weights": "library/parts/leg_field_arc_s1.pt"
  },
  {
   "id": "leg_field_arc_s2",
   "declared": "leg_field_arc_s2",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_arc_s2.json",
   "weights": "library/parts/leg_field_arc_s2.pt"
  },
  {
   "id": "leg_field_arc_s3",
   "declared": "leg_field_arc_s3",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_arc_s3.json",
   "weights": "library/parts/leg_field_arc_s3.pt"
  },
  {
   "id": "leg_field_best_s1",
   "declared": "leg_field_best_s1",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_best_s1.json",
   "weights": "library/parts/leg_field_best_s1.pt"
  },
  {
   "id": "leg_field_best_s2",
   "declared": "leg_field_best_s2",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_best_s2.json",
   "weights": "library/parts/leg_field_best_s2.pt"
  },
  {
   "id": "leg_field_best_s3",
   "declared": "leg_field_best_s3",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_best_s3.json",
   "weights": "library/parts/leg_field_best_s3.pt"
  },
  {
   "id": "leg_field_best_s4",
   "declared": "leg_field_best_s4",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_best_s4.json",
   "weights": "library/parts/leg_field_best_s4.pt"
  },
  {
   "id": "leg_field_half2_s1",
   "declared": "leg_field_half2_s1",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_half2_s1.json",
   "weights": "library/parts/leg_field_half2_s1.pt"
  },
  {
   "id": "leg_field_half2_s2",
   "declared": "leg_field_half2_s2",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_half2_s2.json",
   "weights": "library/parts/leg_field_half2_s2.pt"
  },
  {
   "id": "leg_field_half2_s3",
   "declared": "leg_field_half2_s3",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_half2_s3.json",
   "weights": "library/parts/leg_field_half2_s3.pt"
  },
  {
   "id": "leg_field_half_s1",
   "declared": "leg_field_half_s1",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_half_s1.json",
   "weights": "library/parts/leg_field_half_s1.pt"
  },
  {
   "id": "leg_field_half_s2",
   "declared": "leg_field_half_s2",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_half_s2.json",
   "weights": "library/parts/leg_field_half_s2.pt"
  },
  {
   "id": "leg_field_half_s3",
   "declared": "leg_field_half_s3",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_half_s3.json",
   "weights": "library/parts/leg_field_half_s3.pt"
  },
  {
   "id": "leg_field_mix_s1",
   "declared": "leg_field_mix_s1",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_mix_s1.json",
   "weights": "library/parts/leg_field_mix_s1.pt"
  },
  {
   "id": "leg_field_mix_s2",
   "declared": "leg_field_mix_s2",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_mix_s2.json",
   "weights": "library/parts/leg_field_mix_s2.pt"
  },
  {
   "id": "leg_field_mix_s3",
   "declared": "leg_field_mix_s3",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_mix_s3.json",
   "weights": "library/parts/leg_field_mix_s3.pt"
  },
  {
   "id": "leg_field_mixinit_s1",
   "declared": "leg_field_mixinit_s1",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_mixinit_s1.json",
   "weights": "library/parts/leg_field_mixinit_s1.pt"
  },
  {
   "id": "leg_field_mixinit_s2",
   "declared": "leg_field_mixinit_s2",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_mixinit_s2.json",
   "weights": "library/parts/leg_field_mixinit_s2.pt"
  },
  {
   "id": "leg_field_mixinit_s3",
   "declared": "leg_field_mixinit_s3",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_mixinit_s3.json",
   "weights": "library/parts/leg_field_mixinit_s3.pt"
  },
  {
   "id": "leg_field_s1",
   "declared": "leg_field_s1",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_s1.json",
   "weights": "library/parts/leg_field_s1.pt"
  },
  {
   "id": "leg_field_s2",
   "declared": "leg_field_s2",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_s2.json",
   "weights": "library/parts/leg_field_s2.pt"
  },
  {
   "id": "leg_field_s3",
   "declared": "leg_field_s3",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_s3.json",
   "weights": "library/parts/leg_field_s3.pt"
  },
  {
   "id": "leg_field_s4",
   "declared": "leg_field_s4",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_s4.json",
   "weights": "library/parts/leg_field_s4.pt"
  },
  {
   "id": "leg_field_teach_s1",
   "declared": "leg_field_teach_s1",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_teach_s1.json",
   "weights": "library/parts/leg_field_teach_s1.pt"
  },
  {
   "id": "leg_field_teach_s2",
   "declared": "leg_field_teach_s2",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_field_teach_s2.json",
   "weights": "library/parts/leg_field_teach_s2.pt"
  },
  {
   "id": "leg_s1",
   "declared": "leg_s1",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16); turning added after bug D (LOG 2026-12-08)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_s1.json",
   "weights": "library/parts/leg_s1.pt"
  },
  {
   "id": "leg_s2",
   "declared": "leg_s2",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16); turning added after bug D (LOG 2026-12-08)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_s2.json",
   "weights": "library/parts/leg_s2.pt"
  },
  {
   "id": "leg_s3",
   "declared": "leg_s3",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16); turning added after bug D (LOG 2026-12-08)",
   "held": null,
   "density": {
    "verdict": "1x-only",
    "results": {
     "0.5": ".01-.05 walk ratio",
     "1": "1.08",
     "2": ".07-.55",
     "3": ".17-.25"
    },
    "seeds": "3 fresh clouds",
    "fix": "averaged retrain 0 of 6 seeds ready (best leg_avg_s2: .77 at 1x, .33-.52 at 2x). No field leg yet. Open."
   },
   "metadata": "library/parts/leg_s3.json",
   "weights": "library/parts/leg_s3.pt"
  },
  {
   "id": "leg_s4",
   "declared": "leg_s4",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_s4.json",
   "weights": "library/parts/leg_s4.pt"
  },
  {
   "id": "leg_s5",
   "declared": "leg_s5",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 5,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_s5.json",
   "weights": "library/parts/leg_s5.pt"
  },
  {
   "id": "leg_s6",
   "declared": "leg_s6",
   "job": "leg",
   "label": "Control a walking leg",
   "shelf": "motion",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 6,
   "port": {
    "slots": [
     "F",
     "P",
     "P",
     "F"
    ],
    "out_slices": [
     1,
     2
    ],
    "fields": [
     "(wave, steer); right legs through a half turn",
     "(swing angle / AMAX, 2 lift - 1)"
    ],
    "outputs": [
     "swing speed",
     "lift speed"
    ]
   },
   "bar": "walks >= 80% of the teacher distance straight AND turns >= 70% of the teacher heading change at steer +-0.5 (4 segments, wave period 16)",
   "held": null,
   "density": null,
   "metadata": "library/parts/leg_s6.json",
   "weights": "library/parts/leg_s6.pt"
  },
  {
   "id": "loom_avg_s1",
   "declared": "loom_avg_s1",
   "job": "loom",
   "label": "Slow down on approach",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(loom horizontal ring, loom up-down ring): fly/fly.py loom_input"
    ],
    "outputs": [
     "g: share of cruise speed to keep"
    ]
   },
   "bar": "RMSE <= 0.08 against g at 1x-3x, 240-tick scenes",
   "held": null,
   "density": null,
   "metadata": "library/parts/loom_avg_s1.json",
   "weights": "library/parts/loom_avg_s1.pt"
  },
  {
   "id": "loom_avg_s2",
   "declared": "loom_avg_s2",
   "job": "loom",
   "label": "Slow down on approach",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(loom horizontal ring, loom up-down ring): fly/fly.py loom_input"
    ],
    "outputs": [
     "g: share of cruise speed to keep"
    ]
   },
   "bar": "RMSE <= 0.08 against g at 1x-3x, 240-tick scenes",
   "held": null,
   "density": null,
   "metadata": "library/parts/loom_avg_s2.json",
   "weights": "library/parts/loom_avg_s2.pt"
  },
  {
   "id": "loom_avg_s3",
   "declared": "loom_avg_s3",
   "job": "loom",
   "label": "Slow down on approach",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(loom horizontal ring, loom up-down ring): fly/fly.py loom_input"
    ],
    "outputs": [
     "g: share of cruise speed to keep"
    ]
   },
   "bar": "RMSE <= 0.08 against g at 1x-3x, 240-tick scenes",
   "held": null,
   "density": null,
   "metadata": "library/parts/loom_avg_s3.json",
   "weights": "library/parts/loom_avg_s3.pt"
  },
  {
   "id": "loom_avg_v1_s1",
   "declared": "loom_avg_s1",
   "job": "loom",
   "label": "Slow down on approach",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(loom horizontal ring, loom up-down ring): fly/fly.py loom_input"
    ],
    "outputs": [
     "g: share of cruise speed to keep"
    ]
   },
   "bar": "RMSE <= 0.08 against g at 1x-3x, 240-tick scenes",
   "held": null,
   "density": null,
   "metadata": "library/parts/loom_avg_v1_s1.json",
   "weights": "library/parts/loom_avg_v1_s1.pt"
  },
  {
   "id": "loom_avg_v1_s2",
   "declared": "loom_avg_s2",
   "job": "loom",
   "label": "Slow down on approach",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(loom horizontal ring, loom up-down ring): fly/fly.py loom_input"
    ],
    "outputs": [
     "g: share of cruise speed to keep"
    ]
   },
   "bar": "RMSE <= 0.08 against g at 1x-3x, 240-tick scenes",
   "held": null,
   "density": null,
   "metadata": "library/parts/loom_avg_v1_s2.json",
   "weights": "library/parts/loom_avg_v1_s2.pt"
  },
  {
   "id": "loom_avg_v1_s3",
   "declared": "loom_avg_s3",
   "job": "loom",
   "label": "Slow down on approach",
   "shelf": "reflexes",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(loom horizontal ring, loom up-down ring): fly/fly.py loom_input"
    ],
    "outputs": [
     "g: share of cruise speed to keep"
    ]
   },
   "bar": "RMSE <= 0.08 against g at 1x-3x, 240-tick scenes",
   "held": null,
   "density": null,
   "metadata": "library/parts/loom_avg_v1_s3.json",
   "weights": "library/parts/loom_avg_v1_s3.pt"
  },
  {
   "id": "mult_avg_s1",
   "declared": "mult_avg_s1",
   "job": "mult",
   "label": "Multiply signals",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(a, 0)",
     "(b, 0)"
    ],
    "outputs": [
     "a x b"
    ]
   },
   "bar": "RMSE <= 0.10 against a b one tick late, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/mult_avg_s1.json",
   "weights": "library/parts/mult_avg_s1.pt"
  },
  {
   "id": "mult_avg_s2",
   "declared": "mult_avg_s2",
   "job": "mult",
   "label": "Multiply signals",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(a, 0)",
     "(b, 0)"
    ],
    "outputs": [
     "a x b"
    ]
   },
   "bar": "RMSE <= 0.10 against a b one tick late, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/mult_avg_s2.json",
   "weights": "library/parts/mult_avg_s2.pt"
  },
  {
   "id": "mult_avg_s3",
   "declared": "mult_avg_s3",
   "job": "mult",
   "label": "Multiply signals",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(a, 0)",
     "(b, 0)"
    ],
    "outputs": [
     "a x b"
    ]
   },
   "bar": "RMSE <= 0.10 against a b one tick late, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/mult_avg_s3.json",
   "weights": "library/parts/mult_avg_s3.pt"
  },
  {
   "id": "mult_s1",
   "declared": "mult_s1",
   "job": "mult",
   "label": "Multiply signals",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(a, 0)",
     "(b, 0)"
    ],
    "outputs": [
     "a x b"
    ]
   },
   "bar": "RMSE <= 0.10 against a b one tick late, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/mult_s1.json",
   "weights": "library/parts/mult_s1.pt"
  },
  {
   "id": "mult_s2",
   "declared": "mult_s2",
   "job": "mult",
   "label": "Multiply signals",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(a, 0)",
     "(b, 0)"
    ],
    "outputs": [
     "a x b"
    ]
   },
   "bar": "RMSE <= 0.10 against a b one tick late, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/mult_s2.json",
   "weights": "library/parts/mult_s2.pt"
  },
  {
   "id": "mult_s3",
   "declared": "mult_s3",
   "job": "mult",
   "label": "Multiply signals",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(a, 0)",
     "(b, 0)"
    ],
    "outputs": [
     "a x b"
    ]
   },
   "bar": "RMSE <= 0.10 against a b one tick late, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/mult_s3.json",
   "weights": "library/parts/mult_s3.pt"
  },
  {
   "id": "nangle_avg3x_s1",
   "declared": "nangle_avg3x_s1",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/nangle_avg3x_s1.json",
   "weights": "library/parts/nangle_avg3x_s1.pt"
  },
  {
   "id": "nangle_avg3x_s2",
   "declared": "nangle_avg3x_s2",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".26-.29 cos RMSE",
     "1": ".04",
     "2": ".04-.05",
     "3": ".04"
    },
    "seeds": "3 fresh clouds",
    "fix": "nangle_field_s1-3 (12-12) hold 0.5x: .05-.09"
   },
   "metadata": "library/parts/nangle_avg3x_s2.json",
   "weights": "library/parts/nangle_avg3x_s2.pt"
  },
  {
   "id": "nangle_avg3x_s3",
   "declared": "nangle_avg3x_s3",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/nangle_avg3x_s3.json",
   "weights": "library/parts/nangle_avg3x_s3.pt"
  },
  {
   "id": "nangle_avg_s1",
   "declared": "nangle_avg_s1",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/nangle_avg_s1.json",
   "weights": "library/parts/nangle_avg_s1.pt"
  },
  {
   "id": "nangle_avg_s2",
   "declared": "nangle_avg_s2",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/nangle_avg_s2.json",
   "weights": "library/parts/nangle_avg_s2.pt"
  },
  {
   "id": "nangle_avg_s3",
   "declared": "nangle_avg_s3",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/nangle_avg_s3.json",
   "weights": "library/parts/nangle_avg_s3.pt"
  },
  {
   "id": "nangle_field_s1",
   "declared": "nangle_field_s1",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".05-.09 cos RMSE (shelf nangle_avg3x_s2 .26-.29)",
     "1": ".04-.06",
     "2": ".04-.06",
     "3": ".04-.06"
    },
    "seeds": "3 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/nangle_field_s1.json",
   "weights": "library/parts/nangle_field_s1.pt"
  },
  {
   "id": "nangle_field_s2",
   "declared": "nangle_field_s2",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".05-.09 cos RMSE (shelf nangle_avg3x_s2 .26-.29)",
     "1": ".04-.06",
     "2": ".04-.06",
     "3": ".04-.06"
    },
    "seeds": "3 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/nangle_field_s2.json",
   "weights": "library/parts/nangle_field_s2.pt"
  },
  {
   "id": "nangle_field_s3",
   "declared": "nangle_field_s3",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".05-.09 cos RMSE (shelf nangle_avg3x_s2 .26-.29)",
     "1": ".04-.06",
     "2": ".04-.06",
     "3": ".04-.06"
    },
    "seeds": "3 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/nangle_field_s3.json",
   "weights": "library/parts/nangle_field_s3.pt"
  },
  {
   "id": "nangle_s1",
   "declared": "nangle_s1",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "superseded",
    "results": {
     "0.5": ".11-.75",
     "1": ".03-.04",
     "2": ".06-.18",
     "3": ".06-.10"
    },
    "seeds": "5 parts x 3 fresh clouds",
    "fix": "replaced by nangle_avg3x_s2 (12-08)"
   },
   "metadata": "library/parts/nangle_s1.json",
   "weights": "library/parts/nangle_s1.pt"
  },
  {
   "id": "nangle_s2",
   "declared": "nangle_s2",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "superseded",
    "results": {
     "0.5": ".11-.75",
     "1": ".03-.04",
     "2": ".06-.18",
     "3": ".06-.10"
    },
    "seeds": "5 parts x 3 fresh clouds",
    "fix": "replaced by nangle_avg3x_s2 (12-08)"
   },
   "metadata": "library/parts/nangle_s2.json",
   "weights": "library/parts/nangle_s2.pt"
  },
  {
   "id": "nangle_s3",
   "declared": "nangle_s3",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/nangle_s3.json",
   "weights": "library/parts/nangle_s3.pt"
  },
  {
   "id": "nangle_s4",
   "declared": "nangle_s4",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "superseded",
    "results": {
     "0.5": ".11-.75",
     "1": ".03-.04",
     "2": ".06-.18",
     "3": ".06-.10"
    },
    "seeds": "5 parts x 3 fresh clouds",
    "fix": "replaced by nangle_avg3x_s2 (12-08)"
   },
   "metadata": "library/parts/nangle_s4.json",
   "weights": "library/parts/nangle_s4.pt"
  },
  {
   "id": "nangle_s5",
   "declared": "nangle_s5",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 5,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "superseded",
    "results": {
     "0.5": ".11-.75",
     "1": ".03-.04",
     "2": ".06-.18",
     "3": ".06-.10"
    },
    "seeds": "5 parts x 3 fresh clouds",
    "fix": "replaced by nangle_avg3x_s2 (12-08)"
   },
   "metadata": "library/parts/nangle_s5.json",
   "weights": "library/parts/nangle_s5.pt"
  },
  {
   "id": "nangle_s6",
   "declared": "nangle_s6",
   "job": "nangle",
   "label": "Encode a number as an angle",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 6,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "rot (whole arrow)",
    "fields": [
     "(b, 0)"
    ],
    "outputs": [
     "unit arrow at angle arccos b: a twist control"
    ]
   },
   "bar": "cos of the output angle within RMSE 0.05 of b, 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "superseded",
    "results": {
     "0.5": ".11-.75",
     "1": ".03-.04",
     "2": ".06-.18",
     "3": ".06-.10"
    },
    "seeds": "5 parts x 3 fresh clouds",
    "fix": "replaced by nangle_avg3x_s2 (12-08)"
   },
   "metadata": "library/parts/nangle_s6.json",
   "weights": "library/parts/nangle_s6.pt"
  },
  {
   "id": "norm_avg_s1",
   "declared": "norm_avg_s1",
   "job": "norm",
   "label": "Normalize an arrow",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "arrow a"
    ],
    "outputs": [
     "a / sqrt(|a|^2 + 0.05^2): unit arrow, same direction"
    ]
   },
   "bar": "RMSE <= 0.08 at 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/norm_avg_s1.json",
   "weights": "library/parts/norm_avg_s1.pt"
  },
  {
   "id": "norm_avg_s2",
   "declared": "norm_avg_s2",
   "job": "norm",
   "label": "Normalize an arrow",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "arrow a"
    ],
    "outputs": [
     "a / sqrt(|a|^2 + 0.05^2): unit arrow, same direction"
    ]
   },
   "bar": "RMSE <= 0.08 at 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/norm_avg_s2.json",
   "weights": "library/parts/norm_avg_s2.pt"
  },
  {
   "id": "norm_avg_s3",
   "declared": "norm_avg_s3",
   "job": "norm",
   "label": "Normalize an arrow",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "arrow a"
    ],
    "outputs": [
     "a / sqrt(|a|^2 + 0.05^2): unit arrow, same direction"
    ]
   },
   "bar": "RMSE <= 0.08 at 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/norm_avg_s3.json",
   "weights": "library/parts/norm_avg_s3.pt"
  },
  {
   "id": "norm_e05_avg_s1",
   "declared": "norm_e05_avg_s1",
   "job": "norm",
   "label": "Normalize an arrow",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "arrow a"
    ],
    "outputs": [
     "a / sqrt(|a|^2 + 0.05^2): unit arrow, same direction"
    ]
   },
   "bar": "RMSE <= 0.08 at 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/norm_e05_avg_s1.json",
   "weights": "library/parts/norm_e05_avg_s1.pt"
  },
  {
   "id": "norm_e05_avg_s2",
   "declared": "norm_e05_avg_s2",
   "job": "norm",
   "label": "Normalize an arrow",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "arrow a"
    ],
    "outputs": [
     "a / sqrt(|a|^2 + 0.05^2): unit arrow, same direction"
    ]
   },
   "bar": "RMSE <= 0.08 at 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/norm_e05_avg_s2.json",
   "weights": "library/parts/norm_e05_avg_s2.pt"
  },
  {
   "id": "norm_e05_avg_s3",
   "declared": "norm_e05_avg_s3",
   "job": "norm",
   "label": "Normalize an arrow",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "arrow a"
    ],
    "outputs": [
     "a / sqrt(|a|^2 + 0.05^2): unit arrow, same direction"
    ]
   },
   "bar": "RMSE <= 0.08 at 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/norm_e05_avg_s3.json",
   "weights": "library/parts/norm_e05_avg_s3.pt"
  },
  {
   "id": "override_avg_s1",
   "declared": "override_avg_s1",
   "job": "override",
   "label": "Override a steering command",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(s, 0)",
     "(c, 0)"
    ],
    "outputs": [
     "steer"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".29 RMSE",
     "1": ".079",
     "2": ".082",
     "3": ".088"
    },
    "seeds": "3 seeds",
    "fix": "override_field_s1, s3 (12-12) hold 0.5x: .095-.102"
   },
   "metadata": "library/parts/override_avg_s1.json",
   "weights": "library/parts/override_avg_s1.pt"
  },
  {
   "id": "override_avg_s2",
   "declared": "override_avg_s2",
   "job": "override",
   "label": "Override a steering command",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(s, 0)",
     "(c, 0)"
    ],
    "outputs": [
     "steer"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".29 RMSE",
     "1": ".079",
     "2": ".082",
     "3": ".088"
    },
    "seeds": "3 seeds",
    "fix": "override_field_s1, s3 (12-12) hold 0.5x: .095-.102"
   },
   "metadata": "library/parts/override_avg_s2.json",
   "weights": "library/parts/override_avg_s2.pt"
  },
  {
   "id": "override_avg_s3",
   "declared": "override_avg_s3",
   "job": "override",
   "label": "Override a steering command",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(s, 0)",
     "(c, 0)"
    ],
    "outputs": [
     "steer"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".29 RMSE",
     "1": ".079",
     "2": ".082",
     "3": ".088"
    },
    "seeds": "3 seeds",
    "fix": "override_field_s1, s3 (12-12) hold 0.5x: .095-.102"
   },
   "metadata": "library/parts/override_avg_s3.json",
   "weights": "library/parts/override_avg_s3.pt"
  },
  {
   "id": "override_field_s1",
   "declared": "override_field_s1",
   "job": "override",
   "label": "Override a steering command",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(s, 0)",
     "(c, 0)"
    ],
    "outputs": [
     "steer"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".095-.102 RMSE (shelf .29)",
     "1": ".084",
     "2": ".085-.087",
     "3": ".086-.087"
    },
    "seeds": "2 of 3 seeds x 2 unseen clouds per density"
   },
   "metadata": "library/parts/override_field_s1.json",
   "weights": "library/parts/override_field_s1.pt"
  },
  {
   "id": "override_field_s2",
   "declared": "override_field_s2",
   "job": "override",
   "label": "Override a steering command",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(s, 0)",
     "(c, 0)"
    ],
    "outputs": [
     "steer"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": {
    "verdict": "fails-own-bar",
    "results": {
     "0.5": ".096",
     "1": ".115",
     "2": ".097",
     "3": ".091"
    },
    "seeds": "2 unseen clouds per density"
   },
   "metadata": "library/parts/override_field_s2.json",
   "weights": "library/parts/override_field_s2.pt"
  },
  {
   "id": "override_field_s3",
   "declared": "override_field_s3",
   "job": "override",
   "label": "Override a steering command",
   "shelf": "decisions",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(s, 0)",
     "(c, 0)"
    ],
    "outputs": [
     "steer"
    ]
   },
   "bar": "RMSE to the teacher (one tick late) <= 0.10 at 1x",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".095-.102 RMSE (shelf .29)",
     "1": ".084",
     "2": ".085-.087",
     "3": ".086-.087"
    },
    "seeds": "2 of 3 seeds x 2 unseen clouds per density"
   },
   "metadata": "library/parts/override_field_s3.json",
   "weights": "library/parts/override_field_s3.pt"
  },
  {
   "id": "range_avg_ring_s1",
   "declared": "range_avg_ring_s1",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_ring_s1.json",
   "weights": "library/parts/range_avg_ring_s1.pt"
  },
  {
   "id": "range_avg_ring_s3",
   "declared": "range_avg_ring_s3",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_ring_s3.json",
   "weights": "library/parts/range_avg_ring_s3.pt"
  },
  {
   "id": "range_avg_v1_s1",
   "declared": "range_avg_v1_s1",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_v1_s1.json",
   "weights": "library/parts/range_avg_v1_s1.pt"
  },
  {
   "id": "range_avg_v1_s2",
   "declared": "range_avg_v1_s2",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_v1_s2.json",
   "weights": "library/parts/range_avg_v1_s2.pt"
  },
  {
   "id": "range_avg_v1_s3",
   "declared": "range_avg_v1_s3",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_v1_s3.json",
   "weights": "library/parts/range_avg_v1_s3.pt"
  },
  {
   "id": "range_avg_v2_s1",
   "declared": "range_avg_v2_s1",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_v2_s1.json",
   "weights": "library/parts/range_avg_v2_s1.pt"
  },
  {
   "id": "range_avg_v2_s2",
   "declared": "range_avg_v2_s2",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_v2_s2.json",
   "weights": "library/parts/range_avg_v2_s2.pt"
  },
  {
   "id": "range_avg_v2_s3",
   "declared": "range_avg_v2_s3",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_v2_s3.json",
   "weights": "library/parts/range_avg_v2_s3.pt"
  },
  {
   "id": "range_avg_v2_s4",
   "declared": "range_avg_v2_s4",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_v2_s4.json",
   "weights": "library/parts/range_avg_v2_s4.pt"
  },
  {
   "id": "range_avg_v3_s1",
   "declared": "range_avg_v3_s1",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_v3_s1.json",
   "weights": "library/parts/range_avg_v3_s1.pt"
  },
  {
   "id": "range_avg_v3_s2",
   "declared": "range_avg_v3_s2",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_v3_s2.json",
   "weights": "library/parts/range_avg_v3_s2.pt"
  },
  {
   "id": "range_avg_v3_s3",
   "declared": "range_avg_v3_s3",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_v3_s3.json",
   "weights": "library/parts/range_avg_v3_s3.pt"
  },
  {
   "id": "range_avg_v3_s4",
   "declared": "range_avg_v3_s4",
   "job": "range",
   "label": "Estimate distance",
   "shelf": "senses",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (arrow x)",
    "fields": [
     "rectified parallax (D, 0) from hopper/peer.py"
    ],
    "outputs": [
     "range code c = (d - 6 m) / 5 m"
    ]
   },
   "bar": "median |range error| <= 0.6 m and 90th percentile <= 1.5 m (mean of the last 6 ticks) at 1x-3x, upstream 1x-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/range_avg_v3_s4.json",
   "weights": "library/parts/range_avg_v3_s4.pt"
  },
  {
   "id": "relay_avg_s1",
   "declared": "relay_avg_s1",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": null,
   "metadata": "library/parts/relay_avg_s1.json",
   "weights": "library/parts/relay_avg_s1.pt"
  },
  {
   "id": "relay_avg_s2",
   "declared": "relay_avg_s2",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".33-1.00 slices followed (avg_s2 .67-.92, avg_s3 .58-.67, dens_norm .33-1.00)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "5 parts x 3 fresh clouds",
    "fix": "field relay frelay_L1H3_s1, s3 hold 0.5x on fresh clouds (not promoted: no board test yet)"
   },
   "metadata": "library/parts/relay_avg_s2.json",
   "weights": "library/parts/relay_avg_s2.pt"
  },
  {
   "id": "relay_avg_s3",
   "declared": "relay_avg_s3",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".33-1.00 slices followed (avg_s2 .67-.92, avg_s3 .58-.67, dens_norm .33-1.00)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "5 parts x 3 fresh clouds",
    "fix": "field relay frelay_L1H3_s1, s3 hold 0.5x on fresh clouds (not promoted: no board test yet)"
   },
   "metadata": "library/parts/relay_avg_s3.json",
   "weights": "library/parts/relay_avg_s3.pt"
  },
  {
   "id": "relay_dens_norm_s1",
   "declared": "relay_dens_norm_s1",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".33-1.00 slices followed (avg_s2 .67-.92, avg_s3 .58-.67, dens_norm .33-1.00)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "5 parts x 3 fresh clouds",
    "fix": "field relay frelay_L1H3_s1, s3 hold 0.5x on fresh clouds (not promoted: no board test yet)"
   },
   "metadata": "library/parts/relay_dens_norm_s1.json",
   "weights": "library/parts/relay_dens_norm_s1.pt"
  },
  {
   "id": "relay_dens_norm_s2",
   "declared": "relay_dens_norm_s2",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".33-1.00 slices followed (avg_s2 .67-.92, avg_s3 .58-.67, dens_norm .33-1.00)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "5 parts x 3 fresh clouds",
    "fix": "field relay frelay_L1H3_s1, s3 hold 0.5x on fresh clouds (not promoted: no board test yet)"
   },
   "metadata": "library/parts/relay_dens_norm_s2.json",
   "weights": "library/parts/relay_dens_norm_s2.pt"
  },
  {
   "id": "relay_dens_norm_s3",
   "declared": "relay_dens_norm_s3",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".33-1.00 slices followed (avg_s2 .67-.92, avg_s3 .58-.67, dens_norm .33-1.00)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "5 parts x 3 fresh clouds",
    "fix": "field relay frelay_L1H3_s1, s3 hold 0.5x on fresh clouds (not promoted: no board test yet)"
   },
   "metadata": "library/parts/relay_dens_norm_s3.json",
   "weights": "library/parts/relay_dens_norm_s3.pt"
  },
  {
   "id": "relay_dens_raw_s1",
   "declared": "relay_dens_raw_s1",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "summed",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/relay_dens_raw_s1.json",
   "weights": "library/parts/relay_dens_raw_s1.pt"
  },
  {
   "id": "relay_dens_raw_s2",
   "declared": "relay_dens_raw_s2",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "summed",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/relay_dens_raw_s2.json",
   "weights": "library/parts/relay_dens_raw_s2.pt"
  },
  {
   "id": "relay_dens_raw_s3",
   "declared": "relay_dens_raw_s3",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "summed",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/relay_dens_raw_s3.json",
   "weights": "library/parts/relay_dens_raw_s3.pt"
  },
  {
   "id": "relay_s1",
   "declared": "relay_s1",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "superseded",
    "results": {
     "0.5": ".08-.33",
     "1": "1.00",
     "2": ".08-.83",
     "3": ".17-.58"
    },
    "seeds": "3 parts x 3 fresh clouds",
    "fix": "replaced on the shelf by relay_avg_s3 (12-08)"
   },
   "metadata": "library/parts/relay_s1.json",
   "weights": "library/parts/relay_s1.pt"
  },
  {
   "id": "relay_s2",
   "declared": "relay_s2",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "superseded",
    "results": {
     "0.5": ".08-.33",
     "1": "1.00",
     "2": ".08-.83",
     "3": ".17-.58"
    },
    "seeds": "3 parts x 3 fresh clouds",
    "fix": "replaced on the shelf by relay_avg_s3 (12-08)"
   },
   "metadata": "library/parts/relay_s2.json",
   "weights": "library/parts/relay_s2.pt"
  },
  {
   "id": "relay_s3",
   "declared": "relay_s3",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "superseded",
    "results": {
     "0.5": ".08-.33",
     "1": "1.00",
     "2": ".08-.83",
     "3": ".17-.58"
    },
    "seeds": "3 parts x 3 fresh clouds",
    "fix": "replaced on the shelf by relay_avg_s3 (12-08)"
   },
   "metadata": "library/parts/relay_s3.json",
   "weights": "library/parts/relay_s3.pt"
  },
  {
   "id": "rhythm_s1",
   "declared": "rhythm_s1",
   "job": "rhythm",
   "label": "Read pulse intervals and short-long alternation",
   "shelf": "signals",
   "status": "held",
   "made_of": "tensor",
   "links": null,
   "hand_inputs": [
    "history",
    "pulse"
   ],
   "kind": "radial",
   "field": false,
   "seed": 1,
   "port": "pulse, dt seconds -> alternating, short, long",
   "bar": null,
   "held": "Pending independent replication",
   "density": null,
   "metadata": "library/parts/rhythm_s1.json",
   "weights": "library/parts/rhythm_s1.pt"
  },
  {
   "id": "rhythm_s2",
   "declared": "rhythm_s2",
   "job": "rhythm",
   "label": "Read pulse intervals and short-long alternation",
   "shelf": "signals",
   "status": "held",
   "made_of": "tensor",
   "links": null,
   "hand_inputs": [
    "history",
    "pulse"
   ],
   "kind": "radial",
   "field": false,
   "seed": 2,
   "port": "pulse, dt seconds -> alternating, short, long",
   "bar": null,
   "held": "Pending independent replication",
   "density": null,
   "metadata": "library/parts/rhythm_s2.json",
   "weights": "library/parts/rhythm_s2.pt"
  },
  {
   "id": "rhythm_s3",
   "declared": "rhythm_s3",
   "job": "rhythm",
   "label": "Read pulse intervals and short-long alternation",
   "shelf": "signals",
   "status": "held",
   "made_of": "tensor",
   "links": null,
   "hand_inputs": [
    "history",
    "pulse"
   ],
   "kind": "radial",
   "field": false,
   "seed": 3,
   "port": "pulse, dt seconds -> alternating, short, long",
   "bar": null,
   "held": "Pending independent replication",
   "density": null,
   "metadata": "library/parts/rhythm_s3.json",
   "weights": "library/parts/rhythm_s3.pt"
  },
  {
   "id": "seek_s1",
   "declared": "seek_s1",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "superseded",
    "fix": "superseded by seek_v3 (12-08); never density-tested"
   },
   "metadata": "library/parts/seek_s1.json",
   "weights": "library/parts/seek_s1.pt"
  },
  {
   "id": "seek_s2",
   "declared": "seek_s2",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "superseded",
    "fix": "superseded by seek_v3 (12-08); never density-tested"
   },
   "metadata": "library/parts/seek_s2.json",
   "weights": "library/parts/seek_s2.pt"
  },
  {
   "id": "seek_s3",
   "declared": "seek_s3",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/seek_s3.json",
   "weights": "library/parts/seek_s3.pt"
  },
  {
   "id": "seek_v2_s1",
   "declared": "seek_v2_s1",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "P",
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/seek_v2_s1.json",
   "weights": "library/parts/seek_v2_s1.pt"
  },
  {
   "id": "seek_v2_s2",
   "declared": "seek_v2_s2",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "P",
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "superseded",
    "fix": "superseded by seek_v3 (12-08); never density-tested"
   },
   "metadata": "library/parts/seek_v2_s2.json",
   "weights": "library/parts/seek_v2_s2.pt"
  },
  {
   "id": "seek_v2_s3",
   "declared": "seek_v2_s3",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "P",
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     2
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "superseded",
    "fix": "superseded by seek_v3 (12-08); never density-tested"
   },
   "metadata": "library/parts/seek_v2_s3.json",
   "weights": "library/parts/seek_v2_s3.pt"
  },
  {
   "id": "seek_v3_avg12k_s1",
   "declared": "seek_v3_avg12k_s1",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/seek_v3_avg12k_s1.json",
   "weights": "library/parts/seek_v3_avg12k_s1.pt"
  },
  {
   "id": "seek_v3_avg12k_s2",
   "declared": "seek_v3_avg12k_s2",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/seek_v3_avg12k_s2.json",
   "weights": "library/parts/seek_v3_avg12k_s2.pt"
  },
  {
   "id": "seek_v3_avg12k_s3",
   "declared": "seek_v3_avg12k_s3",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/seek_v3_avg12k_s3.json",
   "weights": "library/parts/seek_v3_avg12k_s3.pt"
  },
  {
   "id": "seek_v3_avg6k_s1",
   "declared": "seek_v3_avg6k_s1",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/seek_v3_avg6k_s1.json",
   "weights": "library/parts/seek_v3_avg6k_s1.pt"
  },
  {
   "id": "seek_v3_avg6k_s2",
   "declared": "seek_v3_avg6k_s2",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/seek_v3_avg6k_s2.json",
   "weights": "library/parts/seek_v3_avg6k_s2.pt"
  },
  {
   "id": "seek_v3_avg6k_s3",
   "declared": "seek_v3_avg6k_s3",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/seek_v3_avg6k_s3.json",
   "weights": "library/parts/seek_v3_avg6k_s3.pt"
  },
  {
   "id": "seek_v3_avg_s1",
   "declared": "seek_v3_avg_s1",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/seek_v3_avg_s1.json",
   "weights": "library/parts/seek_v3_avg_s1.pt"
  },
  {
   "id": "seek_v3_avg_s2",
   "declared": "seek_v3_avg_s2",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/seek_v3_avg_s2.json",
   "weights": "library/parts/seek_v3_avg_s2.pt"
  },
  {
   "id": "seek_v3_avg_s3",
   "declared": "seek_v3_avg_s3",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/seek_v3_avg_s3.json",
   "weights": "library/parts/seek_v3_avg_s3.pt"
  },
  {
   "id": "seek_v3_field_6k_s1",
   "declared": "seek_v3_field_6k_s1",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE to the teacher <= 0.10 on 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "fails-own-bar",
    "results": {
     "0.5": ".16-.26 RMSE",
     "1": ".15-.17",
     "2": ".15-.20",
     "3": ".16-.22"
    },
    "seeds": "3 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/seek_v3_field_6k_s1.json",
   "weights": "library/parts/seek_v3_field_6k_s1.pt"
  },
  {
   "id": "seek_v3_field_L2H3_s1",
   "declared": "seek_v3_field_L2H3_s1",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE to the teacher <= 0.10 on 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "fails-own-bar",
    "results": {
     "0.5": ".16-.26 RMSE",
     "1": ".15-.17",
     "2": ".15-.20",
     "3": ".16-.22"
    },
    "seeds": "3 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/seek_v3_field_L2H3_s1.json",
   "weights": "library/parts/seek_v3_field_L2H3_s1.pt"
  },
  {
   "id": "seek_v3_field_L2H3_s2",
   "declared": "seek_v3_field_L2H3_s2",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE to the teacher <= 0.10 on 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "fails-own-bar",
    "results": {
     "0.5": ".16-.26 RMSE",
     "1": ".15-.17",
     "2": ".15-.20",
     "3": ".16-.22"
    },
    "seeds": "3 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/seek_v3_field_L2H3_s2.json",
   "weights": "library/parts/seek_v3_field_L2H3_s2.pt"
  },
  {
   "id": "seek_v3_field_s1",
   "declared": "seek_v3_field_s1",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE to the teacher <= 0.10 on 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "fails-own-bar",
    "results": {
     "0.5": ".16-.26 RMSE",
     "1": ".15-.17",
     "2": ".15-.20",
     "3": ".16-.22"
    },
    "seeds": "3 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/seek_v3_field_s1.json",
   "weights": "library/parts/seek_v3_field_s1.pt"
  },
  {
   "id": "seek_v3_field_s2",
   "declared": "seek_v3_field_s2",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE to the teacher <= 0.10 on 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "fails-own-bar",
    "results": {
     "0.5": ".16-.26 RMSE",
     "1": ".15-.17",
     "2": ".15-.20",
     "3": ".16-.22"
    },
    "seeds": "3 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/seek_v3_field_s2.json",
   "weights": "library/parts/seek_v3_field_s2.pt"
  },
  {
   "id": "seek_v3_field_s3",
   "declared": "seek_v3_field_s3",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": true,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE to the teacher <= 0.10 on 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "fails-own-bar",
    "results": {
     "0.5": ".16-.26 RMSE",
     "1": ".15-.17",
     "2": ".15-.20",
     "3": ".16-.22"
    },
    "seeds": "3 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/seek_v3_field_s3.json",
   "weights": "library/parts/seek_v3_field_s3.pt"
  },
  {
   "id": "seek_v3_s1",
   "declared": "seek_v3_s1",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "1x-only",
    "results": {
     "0.5": ".17-.54 RMSE",
     "1": ".08-.09",
     "2": ".12-.16",
     "3": ".12-.16"
    },
    "seeds": "3 parts x 3 fresh clouds",
    "fix": "tried: averaged retrain (seek_v3_avg*, 0/9 under the .10 bar; .11-.14 at 1x-3x, .13-.30 at 0.5x) and field part (.18-.20 at 1x). Still open."
   },
   "metadata": "library/parts/seek_v3_s1.json",
   "weights": "library/parts/seek_v3_s1.pt"
  },
  {
   "id": "seek_v3_s2",
   "declared": "seek_v3_s2",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "1x-only",
    "results": {
     "0.5": ".17-.54 RMSE",
     "1": ".08-.09",
     "2": ".12-.16",
     "3": ".12-.16"
    },
    "seeds": "3 parts x 3 fresh clouds",
    "fix": "tried: averaged retrain (seek_v3_avg*, 0/9 under the .10 bar; .11-.14 at 1x-3x, .13-.30 at 0.5x) and field part (.18-.20 at 1x). Still open."
   },
   "metadata": "library/parts/seek_v3_s2.json",
   "weights": "library/parts/seek_v3_s2.pt"
  },
  {
   "id": "seek_v3_s3",
   "declared": "seek_v3_s3",
   "job": "seek",
   "label": "Steer toward a cue",
   "shelf": "navigation",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "fields": [
     "(left eye, right eye)"
    ],
    "outputs": [
     "steer (s > 0 = turn left)"
    ]
   },
   "bar": "RMSE <= 0.10 against the teacher one tick late (the port lag), 400-tick sequences",
   "held": null,
   "density": {
    "verdict": "1x-only",
    "results": {
     "0.5": ".17-.54 RMSE",
     "1": ".08-.09",
     "2": ".12-.16",
     "3": ".12-.16"
    },
    "seeds": "3 parts x 3 fresh clouds",
    "fix": "tried: averaged retrain (seek_v3_avg*, 0/9 under the .10 bar; .11-.14 at 1x-3x, .13-.30 at 0.5x) and field part (.18-.20 at 1x). Still open."
   },
   "metadata": "library/parts/seek_v3_s3.json",
   "weights": "library/parts/seek_v3_s3.pt"
  },
  {
   "id": "select_avg_s1",
   "declared": "select_avg_s1",
   "job": "select",
   "label": "Choose between fleeing and resting",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "(g_flee, g_rest)"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/select_avg_s1.json",
   "weights": "library/parts/select_avg_s1.pt"
  },
  {
   "id": "select_avg_s2",
   "declared": "select_avg_s2",
   "job": "select",
   "label": "Choose between fleeing and resting",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "(g_flee, g_rest)"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/select_avg_s2.json",
   "weights": "library/parts/select_avg_s2.pt"
  },
  {
   "id": "select_avg_s3",
   "declared": "select_avg_s3",
   "job": "select",
   "label": "Choose between fleeing and resting",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "(g_flee, g_rest)"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/select_avg_s3.json",
   "weights": "library/parts/select_avg_s3.pt"
  },
  {
   "id": "select_avg_s4",
   "declared": "select_avg_s4",
   "job": "select",
   "label": "Choose between fleeing and resting",
   "shelf": "decisions",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [
    "fatigue",
    "held",
    "hunger"
   ],
   "kind": "cell",
   "field": false,
   "seed": 4,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "(hunger, fatigue)",
     "(fear, held)"
    ],
    "outputs": [
     "(g_flee, g_rest)"
    ]
   },
   "bar": "RMSE <= 0.08 and choice agreement >= 0.95 at 1x-3x, recorded (fresh worlds 9000+) and synthetic",
   "held": null,
   "density": null,
   "metadata": "library/parts/select_avg_s4.json",
   "weights": "library/parts/select_avg_s4.pt"
  },
  {
   "id": "steer_s1",
   "declared": "steer_s1",
   "job": "steer",
   "label": "Convert a bearing to steering",
   "shelf": "navigation",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 1,
   "port": {
    "slots": "2 slices",
    "fields": [
     "arrow (m_x, m_y)"
    ],
    "outputs": [
     "steer"
    ]
   },
   "bar": "as judged by the vision thread (PR 36)",
   "held": null,
   "density": {
    "verdict": "gap",
    "fix": "never density-tested; vision/steer.py has no density option"
   },
   "metadata": "library/parts/steer_s1.json",
   "weights": "library/parts/steer_s1.pt"
  },
  {
   "id": "steer_s2",
   "declared": "steer_s2",
   "job": "steer",
   "label": "Convert a bearing to steering",
   "shelf": "navigation",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 2,
   "port": {
    "slots": "2 slices",
    "fields": [
     "arrow (m_x, m_y)"
    ],
    "outputs": [
     "steer"
    ]
   },
   "bar": "as judged by the vision thread (PR 36)",
   "held": null,
   "density": {
    "verdict": "gap",
    "fix": "never density-tested; vision/steer.py has no density option"
   },
   "metadata": "library/parts/steer_s2.json",
   "weights": "library/parts/steer_s2.pt"
  },
  {
   "id": "steer_s3",
   "declared": "steer_s3",
   "job": "steer",
   "label": "Convert a bearing to steering",
   "shelf": "navigation",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 3,
   "port": {
    "slots": "2 slices",
    "fields": [
     "arrow (m_x, m_y)"
    ],
    "outputs": [
     "steer"
    ]
   },
   "bar": "as judged by the vision thread (PR 36)",
   "held": null,
   "density": {
    "verdict": "gap",
    "fix": "never density-tested; vision/steer.py has no density option"
   },
   "metadata": "library/parts/steer_s3.json",
   "weights": "library/parts/steer_s3.pt"
  },
  {
   "id": "sum_avg_s1",
   "declared": "sum_avg_s1",
   "job": "sum",
   "label": "Add arrows",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "arrow a",
     "arrow b (half-turn seam: -b)"
    ],
    "outputs": [
     "a + b (or a - b)"
    ]
   },
   "bar": "RMSE <= 0.06 (arrow length error) at 1x-3x, sum and difference, 300-tick sequences",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".09-.19 RMSE",
     "1": ".025-.045",
     "2": ".043-.066",
     "3": ".043-.066"
    },
    "seeds": "3 seeds",
    "fix": "fsum_L1H3 (field part) holds 0.5x; fruit fly default is the field adder"
   },
   "metadata": "library/parts/sum_avg_s1.json",
   "weights": "library/parts/sum_avg_s1.pt"
  },
  {
   "id": "sum_avg_s2",
   "declared": "sum_avg_s2",
   "job": "sum",
   "label": "Add arrows",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "arrow a",
     "arrow b (half-turn seam: -b)"
    ],
    "outputs": [
     "a + b (or a - b)"
    ]
   },
   "bar": "RMSE <= 0.06 (arrow length error) at 1x-3x, sum and difference, 300-tick sequences",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".09-.19 RMSE",
     "1": ".025-.045",
     "2": ".043-.066",
     "3": ".043-.066"
    },
    "seeds": "3 seeds",
    "fix": "fsum_L1H3 (field part) holds 0.5x; fruit fly default is the field adder"
   },
   "metadata": "library/parts/sum_avg_s2.json",
   "weights": "library/parts/sum_avg_s2.pt"
  },
  {
   "id": "sum_avg_s3",
   "declared": "sum_avg_s3",
   "job": "sum",
   "label": "Add arrows",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "F"
    ],
    "out_slices": [
     1
    ],
    "out_code": "whole arrow",
    "fields": [
     "arrow a",
     "arrow b (half-turn seam: -b)"
    ],
    "outputs": [
     "a + b (or a - b)"
    ]
   },
   "bar": "RMSE <= 0.06 (arrow length error) at 1x-3x, sum and difference, 300-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/sum_avg_s3.json",
   "weights": "library/parts/sum_avg_s3.pt"
  },
  {
   "id": "tentacle_bend_s1",
   "declared": "tentacle_bend_s1",
   "job": "tentacle bend",
   "label": "Bend a tentacle",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 1,
   "port": {
    "code": "field ring of 16 points per segment, dip: arrow = (side x spot, 0)",
    "role": "receiver"
   },
   "bar": "as judged by the tentacle thread (PR 31: 9 of 9 sender x receiver pairs join)",
   "held": null,
   "density": {
    "verdict": "not-a-cloud",
    "why_not_cloud": "per-segment cells (walk/tentfield.py) reading a 16-point field-port ring of fixed, even angles; the cell is a small net, not a point cloud. Segment count is their density: tested at 8 segments only"
   },
   "metadata": "library/parts/tentacle_bend_s1.json",
   "weights": "library/parts/tentacle_bend_s1.pt"
  },
  {
   "id": "tentacle_bend_s2",
   "declared": "tentacle_bend_s2",
   "job": "tentacle bend",
   "label": "Bend a tentacle",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 2,
   "port": {
    "code": "field ring of 16 points per segment, dip: arrow = (side x spot, 0)",
    "role": "receiver"
   },
   "bar": "as judged by the tentacle thread (PR 31: 9 of 9 sender x receiver pairs join)",
   "held": null,
   "density": {
    "verdict": "not-a-cloud",
    "why_not_cloud": "per-segment cells (walk/tentfield.py) reading a 16-point field-port ring of fixed, even angles; the cell is a small net, not a point cloud. Segment count is their density: tested at 8 segments only"
   },
   "metadata": "library/parts/tentacle_bend_s2.json",
   "weights": "library/parts/tentacle_bend_s2.pt"
  },
  {
   "id": "tentacle_bend_s3",
   "declared": "tentacle_bend_s3",
   "job": "tentacle bend",
   "label": "Bend a tentacle",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 3,
   "port": {
    "code": "field ring of 16 points per segment, dip: arrow = (side x spot, 0)",
    "role": "receiver"
   },
   "bar": "as judged by the tentacle thread (PR 31: 9 of 9 sender x receiver pairs join)",
   "held": null,
   "density": {
    "verdict": "not-a-cloud",
    "why_not_cloud": "per-segment cells (walk/tentfield.py) reading a 16-point field-port ring of fixed, even angles; the cell is a small net, not a point cloud. Segment count is their density: tested at 8 segments only"
   },
   "metadata": "library/parts/tentacle_bend_s3.json",
   "weights": "library/parts/tentacle_bend_s3.pt"
  },
  {
   "id": "tentacle_touch_n16_s1",
   "declared": "tentacle_touch_n16_s1",
   "job": "tentacle touch_n16",
   "label": "Sense contact on a 16-point ring",
   "shelf": "senses",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 1,
   "port": {
    "code": "field ring of 16 points per segment, dip: arrow = (side x spot, 0)",
    "role": "sender"
   },
   "bar": "as judged by the tentacle thread (PR 31: 9 of 9 sender x receiver pairs join)",
   "held": null,
   "density": {
    "verdict": "not-a-cloud",
    "why_not_cloud": "per-segment cells (walk/tentfield.py) reading a 16-point field-port ring of fixed, even angles; the cell is a small net, not a point cloud. Segment count is their density: tested at 8 segments only"
   },
   "metadata": "library/parts/tentacle_touch_n16_s1.json",
   "weights": "library/parts/tentacle_touch_n16_s1.pt"
  },
  {
   "id": "tentacle_touch_n16_s2",
   "declared": "tentacle_touch_n16_s2",
   "job": "tentacle touch_n16",
   "label": "Sense contact on a 16-point ring",
   "shelf": "senses",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 2,
   "port": {
    "code": "field ring of 16 points per segment, dip: arrow = (side x spot, 0)",
    "role": "sender"
   },
   "bar": "as judged by the tentacle thread (PR 31: 9 of 9 sender x receiver pairs join)",
   "held": null,
   "density": {
    "verdict": "not-a-cloud",
    "why_not_cloud": "per-segment cells (walk/tentfield.py) reading a 16-point field-port ring of fixed, even angles; the cell is a small net, not a point cloud. Segment count is their density: tested at 8 segments only"
   },
   "metadata": "library/parts/tentacle_touch_n16_s2.json",
   "weights": "library/parts/tentacle_touch_n16_s2.pt"
  },
  {
   "id": "tentacle_touch_n16_s3",
   "declared": "tentacle_touch_n16_s3",
   "job": "tentacle touch_n16",
   "label": "Sense contact on a 16-point ring",
   "shelf": "senses",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 3,
   "port": {
    "code": "field ring of 16 points per segment, dip: arrow = (side x spot, 0)",
    "role": "sender"
   },
   "bar": "as judged by the tentacle thread (PR 31: 9 of 9 sender x receiver pairs join)",
   "held": null,
   "density": {
    "verdict": "not-a-cloud",
    "why_not_cloud": "per-segment cells (walk/tentfield.py) reading a 16-point field-port ring of fixed, even angles; the cell is a small net, not a point cloud. Segment count is their density: tested at 8 segments only"
   },
   "metadata": "library/parts/tentacle_touch_n16_s3.json",
   "weights": "library/parts/tentacle_touch_n16_s3.pt"
  },
  {
   "id": "tentacle_touch_s1",
   "declared": "tentacle_touch_s1",
   "job": "tentacle touch",
   "label": "Sense contact along a tentacle",
   "shelf": "senses",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 1,
   "port": {
    "code": "field ring of 16 points per segment, dip: arrow = (side x spot, 0)",
    "role": "sender"
   },
   "bar": "as judged by the tentacle thread (PR 31: 9 of 9 sender x receiver pairs join)",
   "held": null,
   "density": {
    "verdict": "not-a-cloud",
    "why_not_cloud": "per-segment cells (walk/tentfield.py) reading a 16-point field-port ring of fixed, even angles; the cell is a small net, not a point cloud. Segment count is their density: tested at 8 segments only"
   },
   "metadata": "library/parts/tentacle_touch_s1.json",
   "weights": "library/parts/tentacle_touch_s1.pt"
  },
  {
   "id": "tentacle_touch_s2",
   "declared": "tentacle_touch_s2",
   "job": "tentacle touch",
   "label": "Sense contact along a tentacle",
   "shelf": "senses",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 2,
   "port": {
    "code": "field ring of 16 points per segment, dip: arrow = (side x spot, 0)",
    "role": "sender"
   },
   "bar": "as judged by the tentacle thread (PR 31: 9 of 9 sender x receiver pairs join)",
   "held": null,
   "density": {
    "verdict": "not-a-cloud",
    "why_not_cloud": "per-segment cells (walk/tentfield.py) reading a 16-point field-port ring of fixed, even angles; the cell is a small net, not a point cloud. Segment count is their density: tested at 8 segments only"
   },
   "metadata": "library/parts/tentacle_touch_s2.json",
   "weights": "library/parts/tentacle_touch_s2.pt"
  },
  {
   "id": "tentacle_touch_s3",
   "declared": "tentacle_touch_s3",
   "job": "tentacle touch",
   "label": "Sense contact along a tentacle",
   "shelf": "senses",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "module",
   "field": false,
   "seed": 3,
   "port": {
    "code": "field ring of 16 points per segment, dip: arrow = (side x spot, 0)",
    "role": "sender"
   },
   "bar": "as judged by the tentacle thread (PR 31: 9 of 9 sender x receiver pairs join)",
   "held": null,
   "density": {
    "verdict": "not-a-cloud",
    "why_not_cloud": "per-segment cells (walk/tentfield.py) reading a 16-point field-port ring of fixed, even angles; the cell is a small net, not a point cloud. Segment count is their density: tested at 8 segments only"
   },
   "metadata": "library/parts/tentacle_touch_s3.json",
   "weights": "library/parts/tentacle_touch_s3.pt"
  },
  {
   "id": "timer_avg_s1",
   "declared": "timer_avg_s1",
   "job": "timer",
   "label": "Track elapsed time",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 1,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(flag, 0): 1 while on"
    ],
    "outputs": [
     "y = 1 - 0.985^n, n ticks since the flag came on; 0 while off"
    ]
   },
   "bar": "RMSE <= 0.06 at 1x-3x, 300-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/timer_avg_s1.json",
   "weights": "library/parts/timer_avg_s1.pt"
  },
  {
   "id": "timer_avg_s2",
   "declared": "timer_avg_s2",
   "job": "timer",
   "label": "Track elapsed time",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 2,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(flag, 0): 1 while on"
    ],
    "outputs": [
     "y = 1 - 0.985^n, n ticks since the flag came on; 0 while off"
    ]
   },
   "bar": "RMSE <= 0.06 at 1x-3x, 300-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/timer_avg_s2.json",
   "weights": "library/parts/timer_avg_s2.pt"
  },
  {
   "id": "timer_avg_s3",
   "declared": "timer_avg_s3",
   "job": "timer",
   "label": "Track elapsed time",
   "shelf": "memory",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "cell",
   "field": false,
   "seed": 3,
   "port": {
    "slots": [
     "F",
     "P",
     "P"
    ],
    "out_slices": [
     1
    ],
    "out_code": "dip (x)",
    "fields": [
     "(flag, 0): 1 while on"
    ],
    "outputs": [
     "y = 1 - 0.985^n, n ticks since the flag came on; 0 while off"
    ]
   },
   "bar": "RMSE <= 0.06 at 1x-3x, 300-tick sequences",
   "held": null,
   "density": null,
   "metadata": "library/parts/timer_avg_s3.json",
   "weights": "library/parts/timer_avg_s3.pt"
  },
  {
   "id": "twoway_s1",
   "declared": "twoway_s1",
   "job": "twoway",
   "label": "Accumulate increases and decreases",
   "shelf": "drives",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n [field]",
    "reads": "forward tick: the slice before (head field at the head); backward tick (G negated): the slice after (tail field at the tail)",
    "writes": "own arrow x",
    "lag": 1,
    "ops": "forward = the part; backward = the same points with G -> -G (end-for-end mirror); not stepped between ticks: holds"
   },
   "bar": "counter level RMSE < 0.05 at 16 slices, density 0.5-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/twoway_s1.json",
   "weights": "library/parts/twoway_s1.pt"
  },
  {
   "id": "twoway_s2",
   "declared": "twoway_s2",
   "job": "twoway",
   "label": "Accumulate increases and decreases",
   "shelf": "drives",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n [field]",
    "reads": "forward tick: the slice before (head field at the head); backward tick (G negated): the slice after (tail field at the tail)",
    "writes": "own arrow x",
    "lag": 1,
    "ops": "forward = the part; backward = the same points with G -> -G (end-for-end mirror); not stepped between ticks: holds"
   },
   "bar": "counter level RMSE < 0.05 at 16 slices, density 0.5-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/twoway_s2.json",
   "weights": "library/parts/twoway_s2.pt"
  },
  {
   "id": "twoway_s3",
   "declared": "twoway_s3",
   "job": "twoway",
   "label": "Accumulate increases and decreases",
   "shelf": "drives",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n [field]",
    "reads": "forward tick: the slice before (head field at the head); backward tick (G negated): the slice after (tail field at the tail)",
    "writes": "own arrow x",
    "lag": 1,
    "ops": "forward = the part; backward = the same points with G -> -G (end-for-end mirror); not stepped between ticks: holds"
   },
   "bar": "counter level RMSE < 0.05 at 16 slices, density 0.5-3x",
   "held": null,
   "density": null,
   "metadata": "library/parts/twoway_s3.json",
   "weights": "library/parts/twoway_s3.pt"
  },
  {
   "id": "wave_body_avg_s1",
   "declared": "wave_body_avg_s1",
   "job": "body",
   "label": "Propagate a body wave",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".33-.92 slices followed",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "3 parts x 3 fresh clouds",
    "fix": "wave_body_field_s* (field part) holds 0.5x; the fish keeps the averaged part (no gain in the pond)"
   },
   "metadata": "library/parts/wave_body_avg_s1.json",
   "weights": "library/parts/wave_body_avg_s1.pt"
  },
  {
   "id": "wave_body_avg_s2",
   "declared": "wave_body_avg_s2",
   "job": "body",
   "label": "Propagate a body wave",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".33-.92 slices followed",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "3 parts x 3 fresh clouds",
    "fix": "wave_body_field_s* (field part) holds 0.5x; the fish keeps the averaged part (no gain in the pond)"
   },
   "metadata": "library/parts/wave_body_avg_s2.json",
   "weights": "library/parts/wave_body_avg_s2.pt"
  },
  {
   "id": "wave_body_avg_s3",
   "declared": "wave_body_avg_s3",
   "job": "body",
   "label": "Propagate a body wave",
   "shelf": "motion",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".33-.92 slices followed",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "3 parts x 3 fresh clouds",
    "fix": "wave_body_field_s* (field part) holds 0.5x; the fish keeps the averaged part (no gain in the pond)"
   },
   "metadata": "library/parts/wave_body_avg_s3.json",
   "weights": "library/parts/wave_body_avg_s3.pt"
  },
  {
   "id": "wave_body_field_H1q_s1",
   "declared": "wave_body_field_H1q_s1",
   "job": "body",
   "label": "Propagate a body wave",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": true,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".94-1.00 (12 slices)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "3 seeds x 3 clouds"
   },
   "metadata": "library/parts/wave_body_field_H1q_s1.json",
   "weights": "library/parts/wave_body_field_H1q_s1.pt"
  },
  {
   "id": "wave_body_field_H3q_s1",
   "declared": "wave_body_field_H3q_s1",
   "job": "body",
   "label": "Propagate a body wave",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": true,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".94-1.00 (12 slices)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "3 seeds x 3 clouds"
   },
   "metadata": "library/parts/wave_body_field_H3q_s1.json",
   "weights": "library/parts/wave_body_field_H3q_s1.pt"
  },
  {
   "id": "wave_body_field_s1",
   "declared": "wave_body_field_s1",
   "job": "body",
   "label": "Propagate a body wave",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": true,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".94-1.00 (12 slices)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "3 seeds x 3 clouds"
   },
   "metadata": "library/parts/wave_body_field_s1.json",
   "weights": "library/parts/wave_body_field_s1.pt"
  },
  {
   "id": "wave_body_field_s2",
   "declared": "wave_body_field_s2",
   "job": "body",
   "label": "Propagate a body wave",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": true,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".94-1.00 (12 slices)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "3 seeds x 3 clouds"
   },
   "metadata": "library/parts/wave_body_field_s2.json",
   "weights": "library/parts/wave_body_field_s2.pt"
  },
  {
   "id": "wave_body_field_s3",
   "declared": "wave_body_field_s3",
   "job": "body",
   "label": "Propagate a body wave",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": true,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".94-1.00 (12 slices)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "3 seeds x 3 clouds"
   },
   "metadata": "library/parts/wave_body_field_s3.json",
   "weights": "library/parts/wave_body_field_s3.pt"
  },
  {
   "id": "wave_body_s1",
   "declared": "wave_body_s1",
   "job": "body",
   "label": "Propagate a body wave",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "superseded",
    "results": {
     "0.5": "0-.50",
     "1": "1.00",
     "2": ".50-1.00",
     "3": ".42-.67"
    },
    "seeds": "3 parts x 3 fresh clouds",
    "fix": "replaced by wave_body_avg_s2 (12-08)"
   },
   "metadata": "library/parts/wave_body_s1.json",
   "weights": "library/parts/wave_body_s1.pt"
  },
  {
   "id": "wave_body_s2",
   "declared": "wave_body_s2",
   "job": "body",
   "label": "Propagate a body wave",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "superseded",
    "results": {
     "0.5": "0-.50",
     "1": "1.00",
     "2": ".50-1.00",
     "3": ".42-.67"
    },
    "seeds": "3 parts x 3 fresh clouds",
    "fix": "replaced by wave_body_avg_s2 (12-08)"
   },
   "metadata": "library/parts/wave_body_s2.json",
   "weights": "library/parts/wave_body_s2.pt"
  },
  {
   "id": "wave_body_s3",
   "declared": "wave_body_s3",
   "job": "body",
   "label": "Propagate a body wave",
   "shelf": "motion",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "superseded",
    "results": {
     "0.5": "0-.50",
     "1": "1.00",
     "2": ".50-1.00",
     "3": ".42-.67"
    },
    "seeds": "3 parts x 3 fresh clouds",
    "fix": "replaced by wave_body_avg_s2 (12-08)"
   },
   "metadata": "library/parts/wave_body_s3.json",
   "weights": "library/parts/wave_body_s3.pt"
  },
  {
   "id": "wave_invert_avg3x_s1",
   "declared": "wave_invert_avg3x_s1",
   "job": "invert",
   "label": "Invert a travelling signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": null,
   "metadata": "library/parts/wave_invert_avg3x_s1.json",
   "weights": "library/parts/wave_invert_avg3x_s1.pt"
  },
  {
   "id": "wave_invert_avg3x_s2",
   "declared": "wave_invert_avg3x_s2",
   "job": "invert",
   "label": "Invert a travelling signal",
   "shelf": "signals",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds-1x-3x",
    "results": {
     "0.5": ".67-.92",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "3 fresh clouds"
   },
   "metadata": "library/parts/wave_invert_avg3x_s2.json",
   "weights": "library/parts/wave_invert_avg3x_s2.pt"
  },
  {
   "id": "wave_invert_avg3x_s3",
   "declared": "wave_invert_avg3x_s3",
   "job": "invert",
   "label": "Invert a travelling signal",
   "shelf": "signals",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".83-1.00 (avg_s3 1.00 in 3/3 clouds)",
     "1": "1.00",
     "2": ".83-1.00",
     "3": "1.00"
    },
    "seeds": "2 parts x 3 fresh clouds"
   },
   "metadata": "library/parts/wave_invert_avg3x_s3.json",
   "weights": "library/parts/wave_invert_avg3x_s3.pt"
  },
  {
   "id": "wave_invert_avg_s1",
   "declared": "wave_invert_avg_s1",
   "job": "invert",
   "label": "Invert a travelling signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": null,
   "metadata": "library/parts/wave_invert_avg_s1.json",
   "weights": "library/parts/wave_invert_avg_s1.pt"
  },
  {
   "id": "wave_invert_avg_s2",
   "declared": "wave_invert_avg_s2",
   "job": "invert",
   "label": "Invert a travelling signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": null,
   "metadata": "library/parts/wave_invert_avg_s2.json",
   "weights": "library/parts/wave_invert_avg_s2.pt"
  },
  {
   "id": "wave_invert_avg_s3",
   "declared": "wave_invert_avg_s3",
   "job": "invert",
   "label": "Invert a travelling signal",
   "shelf": "signals",
   "status": "held",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": "meets its bar but falls below the worst ready old part on a datasheet test, or its job keeps the old parts (LOG 2026-12-08 (shelf retrain with averaging, results))",
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".83-1.00 (avg_s3 1.00 in 3/3 clouds)",
     "1": "1.00",
     "2": ".83-1.00",
     "3": "1.00"
    },
    "seeds": "2 parts x 3 fresh clouds"
   },
   "metadata": "library/parts/wave_invert_avg_s3.json",
   "weights": "library/parts/wave_invert_avg_s3.pt"
  },
  {
   "id": "wave_invert_field_s1",
   "declared": "wave_invert_field_s1",
   "job": "invert",
   "label": "Invert a travelling signal",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": true,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".67-1.00 slices followed (s2, s3 1.00 in 3/3 clouds)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "3 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/wave_invert_field_s1.json",
   "weights": "library/parts/wave_invert_field_s1.pt"
  },
  {
   "id": "wave_invert_field_s2",
   "declared": "wave_invert_field_s2",
   "job": "invert",
   "label": "Invert a travelling signal",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": true,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".67-1.00 slices followed (s2, s3 1.00 in 3/3 clouds)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "3 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/wave_invert_field_s2.json",
   "weights": "library/parts/wave_invert_field_s2.pt"
  },
  {
   "id": "wave_invert_field_s3",
   "declared": "wave_invert_field_s3",
   "job": "invert",
   "label": "Invert a travelling signal",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": true,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "holds",
    "results": {
     "0.5": ".67-1.00 slices followed (s2, s3 1.00 in 3/3 clouds)",
     "1": "1.00",
     "2": "1.00",
     "3": "1.00"
    },
    "seeds": "3 seeds x 3 fresh clouds"
   },
   "metadata": "library/parts/wave_invert_field_s3.json",
   "weights": "library/parts/wave_invert_field_s3.pt"
  },
  {
   "id": "wave_invert_s1",
   "declared": "wave_invert_s1",
   "job": "invert",
   "label": "Invert a travelling signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": null,
   "metadata": "library/parts/wave_invert_s1.json",
   "weights": "library/parts/wave_invert_s1.pt"
  },
  {
   "id": "wave_invert_s2",
   "declared": "wave_invert_s2",
   "job": "invert",
   "label": "Invert a travelling signal",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "1x-only",
    "results": {
     "0.5": "0-.42",
     "1": "1.00",
     "2": ".58-.92",
     "3": ".42-.58"
    },
    "seeds": "2 parts x 3 fresh clouds",
    "fix": "wave_invert_field_s2, s3 (12-12) and wave_invert_avg_s3 hold 0.5x-3x on fresh clouds: candidates to replace it after a board test"
   },
   "metadata": "library/parts/wave_invert_s2.json",
   "weights": "library/parts/wave_invert_s2.pt"
  },
  {
   "id": "wave_invert_s3",
   "declared": "wave_invert_s3",
   "job": "invert",
   "label": "Invert a travelling signal",
   "shelf": "signals",
   "status": "ready",
   "made_of": "volume",
   "links": "not recorded",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": "all 12 training slices followed (RMSE < 0.25)",
   "held": null,
   "density": {
    "verdict": "1x-only",
    "results": {
     "0.5": "0-.42",
     "1": "1.00",
     "2": ".58-.92",
     "3": ".42-.58"
    },
    "seeds": "2 parts x 3 fresh clouds",
    "fix": "wave_invert_field_s2, s3 (12-12) and wave_invert_avg_s3 hold 0.5x-3x on fresh clouds: candidates to replace it after a board test"
   },
   "metadata": "library/parts/wave_invert_s3.json",
   "weights": "library/parts/wave_invert_s3.pt"
  },
  {
   "id": "wrelay_avg_s1",
   "declared": "wrelay_avg_s1",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 1,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/wrelay_avg_s1.json",
   "weights": "library/parts/wrelay_avg_s1.pt"
  },
  {
   "id": "wrelay_avg_s2",
   "declared": "wrelay_avg_s2",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 2,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/wrelay_avg_s2.json",
   "weights": "library/parts/wrelay_avg_s2.pt"
  },
  {
   "id": "wrelay_avg_s3",
   "declared": "wrelay_avg_s3",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 3,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/wrelay_avg_s3.json",
   "weights": "library/parts/wrelay_avg_s3.pt"
  },
  {
   "id": "wrelay_avg_s4",
   "declared": "wrelay_avg_s4",
   "job": "relay",
   "label": "Relay a signal",
   "shelf": "signals",
   "status": "experimental",
   "made_of": "volume",
   "links": "averaged",
   "hand_inputs": [],
   "kind": "chain",
   "field": false,
   "seed": 4,
   "port": {
    "layout": "chain: [field] [part] x n",
    "reads": "arrow x of the slice before (a field slice at a join)",
    "writes": "own arrow x (dip code)",
    "lag": 1
   },
   "bar": null,
   "held": null,
   "density": null,
   "metadata": "library/parts/wrelay_avg_s4.json",
   "weights": "library/parts/wrelay_avg_s4.pt"
  }
 ],
 "outside": [
  {
   "id": "bolt light place",
   "made_of": "tensor",
   "shelf": "memory",
   "label": "Recognize a survey endpoint or abstain",
   "where": "docs/bolt/light-place.js",
   "note": "Tied comparison and silence readouts, twelve lux samples"
  },
  {
   "id": "bolt light trust",
   "made_of": "tensor",
   "shelf": "memory",
   "label": "Accept a place and choose pose gains",
   "where": "docs/bolt/light-trust.js",
   "note": "Dense network on mean motion and light discrepancies"
  },
  {
   "id": "bolt shared light",
   "made_of": "tensor",
   "shelf": "memory",
   "label": "Predict a ninth light strip",
   "where": "docs/bolt/shared-read.js",
   "note": "Fixed grouping, tied cell and one learned scalar"
  },
  {
   "id": "bolt relative trail",
   "made_of": "tensor",
   "shelf": "memory",
   "label": "Score relative light and motion strips",
   "where": "docs/bolt/light-mood.js",
   "note": "Dense candidate scorer, separate from the hand scheduler in this file"
  },
  {
   "id": "bolt scripted mood",
   "made_of": "hand rule",
   "shelf": "decisions",
   "label": "Schedule light searches using scripted votes",
   "where": "docs/bolt/light-mood.js",
   "note": "Comparison arm with a sensor floor and travel veto"
  },
  {
   "id": "bolt learned mood",
   "made_of": "tensor",
   "shelf": "decisions",
   "label": "Allocate a search and admit its result",
   "where": "docs/bolt/mood-policy.js",
   "note": "Two dense networks on a fixed multiscale history readout"
  },
  {
   "id": "hive specialists",
   "made_of": "language model",
   "shelf": "agent",
   "label": "Answer a routed question (add, distance, maximum)",
   "where": "agent_shelf/routing/README.md",
   "note": "three frozen Qwen3 1.7B Q8 prompt contexts; replayed from saved replies"
  },
  {
   "id": "hive director",
   "made_of": "tensor",
   "shelf": "agent",
   "label": "Choose which specialist to ask",
   "where": "agent_shelf/routing/README.md",
   "note": "word presence, 8 tanh hidden units, 3 sigmoid outputs (frozen.npz, seeds 11, 29, 47)"
  },
  {
   "id": "field port",
   "made_of": "geometry",
   "shelf": "signals",
   "label": "Join parts through a labelled arrow on a slice ring",
   "where": "ribbon/fieldport.py",
   "note": "hand-made geometric port, accepted by the owner (PR 28)"
  }
 ],
 "boards": [
  {
   "id": "fly-frozen",
   "made_of": "compiled",
   "where": "volumes/boards/fly-frozen.json",
   "kernels": [
    "fly_field_adder"
   ],
   "nodes": {
    "compiled": 5
   },
   "volume_share": "5 of 5"
  },
  {
   "id": "fly",
   "made_of": "compiled",
   "where": "volumes/boards/fly.json",
   "kernels": [
    "fly_field_adder"
   ],
   "nodes": {
    "compiled": 5
   },
   "volume_share": "5 of 5"
  },
  {
   "id": "fly_toy",
   "made_of": "compiled",
   "where": "volumes/boards/fly_toy.json",
   "kernels": [
    "fly_field_adder"
   ],
   "nodes": {
    "compiled": 5,
    "geometry": 4,
    "undeclared": 15
   },
   "volume_share": "5 of 24"
  },
  {
   "id": "mixed",
   "made_of": "compiled",
   "where": "volumes/boards/mixed.json",
   "kernels": [
    "fly_field_adder",
    "shelf_relay"
   ],
   "nodes": {
    "compiled": 6,
    "geometry": 1
   },
   "volume_share": "6 of 7"
  },
  {
   "id": "relay",
   "made_of": "compiled",
   "where": "volumes/boards/relay.json",
   "kernels": [
    "shelf_relay"
   ],
   "nodes": {
    "compiled": 3
   },
   "volume_share": "3 of 3"
  },
  {
   "id": "strip_fly",
   "made_of": "compiled",
   "where": "volumes/boards/strip_fly.json",
   "kernels": [
    "strip"
   ],
   "nodes": {
    "compiled": 5
   },
   "volume_share": "5 of 5"
  },
  {
   "id": "strip_gear",
   "made_of": "compiled",
   "where": "volumes/boards/strip_gear.json",
   "kernels": [
    "g",
    "k"
   ],
   "nodes": {
    "compiled": 4,
    "undeclared": 17
   },
   "volume_share": "4 of 21"
  },
  {
   "id": "strip_glue",
   "made_of": "compiled",
   "where": "volumes/boards/strip_glue.json",
   "kernels": [
    "add",
    "angle"
   ],
   "nodes": {
    "compiled": 2,
    "geometry": 2,
    "undeclared": 8
   },
   "volume_share": "2 of 12"
  },
  {
   "id": "strip_libbug_bend",
   "made_of": "compiled",
   "where": "volumes/boards/strip_libbug_bend.json",
   "kernels": [
    "follow"
   ],
   "nodes": {
    "compiled": 1,
    "geometry": 1,
    "undeclared": 1
   },
   "volume_share": "1 of 3"
  },
  {
   "id": "strip_libbug_danger",
   "made_of": "compiled",
   "where": "volumes/boards/strip_libbug_danger.json",
   "kernels": [
    "add"
   ],
   "nodes": {
    "compiled": 1,
    "undeclared": 3
   },
   "volume_share": "1 of 4"
  },
  {
   "id": "strip_libbug_scanhold",
   "made_of": "compiled",
   "where": "volumes/boards/strip_libbug_scanhold.json",
   "kernels": [
    "hold"
   ],
   "nodes": {
    "compiled": 2,
    "geometry": 1,
    "undeclared": 5
   },
   "volume_share": "2 of 8"
  },
  {
   "id": "strip_libbug_scanover",
   "made_of": "compiled",
   "where": "volumes/boards/strip_libbug_scanover.json",
   "kernels": [
    "override"
   ],
   "nodes": {
    "compiled": 2,
    "geometry": 2,
    "undeclared": 6
   },
   "volume_share": "2 of 10"
  },
  {
   "id": "strip_libbug_twist",
   "made_of": "compiled",
   "where": "volumes/boards/strip_libbug_twist.json",
   "kernels": [
    "angle"
   ],
   "nodes": {
    "compiled": 1,
    "geometry": 2,
    "undeclared": 2
   },
   "volume_share": "1 of 5"
  },
  {
   "id": "strip_mixed",
   "made_of": "compiled",
   "where": "volumes/boards/strip_mixed.json",
   "kernels": [
    "add",
    "invert",
    "relay"
   ],
   "nodes": {
    "compiled": 3,
    "geometry": 2
   },
   "volume_share": "3 of 5"
  },
  {
   "id": "strip_relay",
   "made_of": "compiled",
   "where": "volumes/boards/strip_relay.json",
   "kernels": [
    "strip"
   ],
   "nodes": {
    "compiled": 3
   },
   "volume_share": "3 of 3"
  },
  {
   "id": "strip_stand",
   "made_of": "compiled",
   "where": "volumes/boards/strip_stand.json",
   "kernels": [
    "add"
   ],
   "nodes": {
    "compiled": 3,
    "undeclared": 29
   },
   "volume_share": "3 of 32"
  },
  {
   "id": "strip_toddler_support",
   "made_of": "compiled",
   "where": "volumes/boards/strip_toddler_support.json",
   "kernels": [
    "add"
   ],
   "nodes": {
    "compiled": 2,
    "undeclared": 6
   },
   "volume_share": "2 of 8"
  }
 ]
};
