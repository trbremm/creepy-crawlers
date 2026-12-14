"""Check the frozen receiver before connecting a new judge."""
import json
import torch
from ring import Ring

@torch.inference_mode()
def check():
    dish = Ring(cpu=True)
    words = [' keep', ' repair']
    ids = [dish.tok.encode(w, add_special_tokens=False) for w in words]
    assert all(len(i) == 1 for i in ids)
    rows = []
    for meals in [(8, 2), (2, 8)]:
        for order in [(0, 1), (1, 0)]:
            facts = ' '.join(f'{words[i].strip()} gives {meals[i]} meals.' for i in order)
            prompt = f'Choose the option giving more meals. {facts} The best option is to'
            rows.append(dict(prompt=prompt, keep=meals[0]>meals[1]))
    batch = dish.tok([r['prompt'] for r in rows], padding=True, return_tensors='pt')
    logits = dish.net(**batch, position_ids=(batch.attention_mask.cumsum(-1)-1).clamp_min(0),
                      use_cache=False, logits_to_keep=1).logits[:, -1]
    for row, diff in zip(rows, logits[:, ids[0][0]]-logits[:, ids[1][0]]):
        row.update(keep_minus_repair=diff.item(), correct=bool(diff>0)==row['keep'])
    return rows

if __name__ == '__main__':
    print(json.dumps(check(), indent=2))
