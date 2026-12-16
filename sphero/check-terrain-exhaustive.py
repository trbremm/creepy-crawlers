"""Exhaust the region alphabet against the emitted browser coefficients."""
import json
from pathlib import Path
import torch

torch.set_num_threads(2)
torch.set_default_dtype(torch.float64)
source = Path(__file__).resolve().parents[1] / "docs/bolt/recall/terrain-or.js"
model = json.loads(source.read_text().split("export default ")[1].strip().rstrip(";"))
w = torch.eye(248) * model["selfGain"]
for i, row in enumerate(model["edges"]):
    w[i, row[::2]] = torch.tensor(row[1::2])
drive = torch.tensor(model["bias"]).repeat(31, 1)
drive[:15] += torch.tensor(model["gfree"])
minimum = float("inf")
for masks in torch.arange(65536).split(512):
    bits = ((masks[:, None] >> torch.arange(16)) & 1).double()
    expected = torch.cat([bits.any(1, keepdim=True), bits.view(-1, 4, 4).any(2)], 1)
    batch = drive.repeat(len(masks), 1, 1)
    batch[:, 15:] += (2*bits-1)[:, :, None] * torch.tensor(model["gin"])
    x = batch.flatten(1)
    h = torch.zeros_like(x)
    for _ in range(model["steps"]):
        h = .5 * (h + torch.tanh(x + h @ w.T))
    logits = h.view(-1, 31, 8)[:, [0, 3, 4, 5, 6]] @ torch.tensor(model["ro"]) + model["offset"]
    assert torch.equal(logits > 0, expected), masks[(logits > 0).ne(expected).any(1)]
    minimum = min(minimum, logits.abs().min().item())
print("65536 region patterns, minimum absolute logit", minimum)
