# The compiled Godot fly in a browser

Godot 4.6 exported the planar arena with its frozen generated controller to a single-threaded Web release. The browser test loaded the embedded canvas, waited for the fly at its starting target, placed a new target on the other side, observed the fly approach it, and reset the arena with Escape. The scene and controller run inside the Godot Web runtime.

With software-rendered Chrome, the first build had 167 ms median and 192 ms p95 animation frame gaps. Limiting the Web arena to one physics callback per displayed frame reduced those gaps to 58 ms and 92 ms in the same check. Controller steps remain 1 ms in simulated time. These measurements include the browser, software renderer and capture workload. The browser can fall behind wall-clock time.

[Browser arena](../../docs/godot-fly/index.html) · [Export instructions](../../volumes/GODOT.md#export-to-web)
