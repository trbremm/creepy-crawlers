"""Single-site Smol graft, one midpoint fixed before running."""
import os,json,torch
from pathlib import Path
from transformers import AutoModelForCausalLM,AutoTokenizer
from .adapt import read,HERE

@torch.inference_mode()
def run():
    env=Path(os.environ['DISH'])/'models/smol'
    tok=AutoTokenizer.from_pretrained(env,local_files_only=True)
    net=AutoModelForCausalLM.from_pretrained(env,local_files_only=True).eval().cuda()
    rows=[r for r in read('test','smol') if r['name']=='reply']
    x=tok([r['prompt'] for r in rows],return_tensors='pt').input_ids.cuda()
    ids=[tok.encode(c,add_special_tokens=False)[0] for c in '01XY']
    site=(x[0]!=x[1]).nonzero().item()
    assert all((x[i]!=x[i+1]).nonzero().item()==site for i in range(0,8,2))
    def decide():
        scores=net(x,use_cache=False).logits[:,-1,ids]
        return ''.join('01XY'[i] for i in scores.argmax(-1).tolist())
    out=dict(position=site,layer=15,base=decide())
    assert out['base']==''.join(r['action'] for r in rows)
    # Pairs differ in one digit. The adjacent equals sign already precedes that digit.
    for name,pos,flip in [('self',site,0),('opposite',site,1),('control',site+1,1)]:
        def patch(mod,inputs,output):
            h=output[0] if isinstance(output,tuple) else output
            assert h.ndim==3
            h[:,pos]=h[[i^flip for i in range(8)],pos].clone()
        hook=net.model.layers[14].register_forward_hook(patch)
        try: out[name]=decide()
        finally: hook.remove()
    out['control_token']=tok.decode(x[0,site+1].item())
    print(out)
    with (HERE/'graft.json').open('x') as f: json.dump(out,f,indent=2)

if __name__=='__main__': run()
