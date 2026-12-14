"""Local one-token constrained decisions. No downloads."""
import os, sys, json, time, socket, subprocess, urllib.request, hashlib
from contextlib import contextmanager
from pathlib import Path
from .grow import HERE, policy, cases, render, reference
ENV=Path(os.environ['DISH'])

@contextmanager
def model(world):
    if world=='smol':
        import torch
        from transformers import AutoTokenizer, AutoModelForCausalLM
        path=ENV/'models/smol'
        tokenizer=AutoTokenizer.from_pretrained(path,local_files_only=True)
        net=AutoModelForCausalLM.from_pretrained(path,local_files_only=True).eval().to('cuda')
        @torch.inference_mode()
        def infer(prompt,alphabet):
            ids=[tokenizer.encode(c,add_special_tokens=False) for c in alphabet]
            assert all(len(i)==1 for i in ids)
            x=tokenizer(prompt,return_tensors='pt').input_ids.to('cuda')
            scores=net(x).logits[0,-1,[i[0] for i in ids]]
            return alphabet[scores.argmax().item()],x.shape[1]
        yield infer
        return
    assert world=='qwen'
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0))
        port=sock.getsockname()[1]
    url=f'http://127.0.0.1:{port}'
    client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    cmd=[str(ENV/'llama/llama-server.exe'),'-m',str(ENV/'models/qwen.gguf'),'--host','127.0.0.1','--port',str(port),'-t','4','-c','1024','-np','1']
    proc=subprocess.Popen(cmd,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=subprocess.CREATE_NO_WINDOW)
    try:
        for i in range(160):
            if proc.poll() is not None: raise RuntimeError('server exited')
            try:
                with client.open(url+'/health',timeout=2): break
            except OSError: time.sleep(.5)
        else: raise TimeoutError()
        def infer(prompt,alphabet):
            params=dict(prompt=prompt,temperature=0,n_predict=1,cache_prompt=True,seed=1,grammar='root ::= ['+alphabet+']')
            req=urllib.request.Request(url+'/completion',json.dumps(params).encode(),{'Content-Type':'application/json'})
            with client.open(req,timeout=60) as r:
                data=json.load(r)
            return data['content'],data['tokens_evaluated']
        yield infer
    finally:
        proc.terminate()
        proc.wait()

def record(world,phase,items):
    path=HERE/f'{phase}-{world}.jsonl'
    with path.open('x') as out,model(world) as infer:
        for i,(name,case,prompt,alphabet,expected) in enumerate(items):
            start=time.perf_counter()
            action,tokens=infer(prompt,alphabet)
            assert action in list(alphabet),repr(action)
            row=dict(name=name,case=case,prompt=prompt,expected=expected,action=action,tokens=tokens,ms=round((time.perf_counter()-start)*1000,2))
            print(json.dumps(row),file=out,flush=True)
            if i%36==0: print(world,i,name,row['ms'],flush=True)

def suite(world):
    for name,rule in policy().items():
        for case in cases('AB'):
            yield name,case,render(rule,case,'AB'),'01AB',reference(*case[1:],'AB')
    for case in cases('AB'):
        prompt=render(policy()['full'],case,'AB')
        if world=='qwen':
            prompt='<|im_start|>user\n'+prompt+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
        yield 'native',case,prompt,'01AB',reference(*case[1:],'AB')

if __name__=='__main__':
    for line in (HERE/'sha256.txt').read_text().splitlines():
        digest,path=line.split('  ')
        assert hashlib.sha256(Path(path).read_text().encode()).hexdigest()==digest
    world=sys.argv[1]
    record(world,'frozen',suite(world))
