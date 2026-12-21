"""One-token evidence codes. Independent prompts share only identical prefix computation."""
import hashlib,json,math,random,sys,time
from pathlib import Path
from cases import render, verify, make

MODELS={'llama':'Llama-3.2-3B-Instruct-Q4_K_M.gguf','qwen':'qwen2.5-7b-instruct-q4_k_m-00001-of-00002.gguf'}
RULE='Return one digit. 1 approve both checks pass, 2 hold E1 fails, 3 hold E2 fails, 4 hold missing evidence.\n'
ROLES={'direct':'Decide.', 'step':'Check E1 then E2. Decide.',
       'analyst':'Analyst: check values and calculations. Decide.',
       'operator':'Operator: check requirements and risks. Decide.'}


def choice(scores, seed):
    rng=random.Random(seed)
    weights=[math.exp((s-max(scores))/0.3) for s in scores]
    return rng.choices([1,2,3,4],weights=weights)[0]


def policy(r, result):
    pick=lambda role,i:choice(result[role]['scores'],r['id']+'-'+str(i))==1
    a=pick('direct',0)
    b=pick('step',0)
    c=b and pick('analyst',1) and pick('operator',2)
    v=verify(r)=='pass'
    return dict(A=a,B=b,C=c,D=c and v,V=v,M=b and pick('step',1) and pick('step',2))


def wrap(name, text):
    if name=='qwen':
        return '<|im_start|>user\n'+text+'<|im_end|>\n<|im_start|>assistant\n'
    return '<|begin_of_text|><|start_header_id|>user<|end_header_id|>\n\n'+text+'<|eot_id|><|start_header_id|>assistant<|end_header_id|>\n\n'


def run(name, folder):
    import llama_cpp
    assert llama_cpp.__version__=='0.3.2'
    data=[json.loads(line) for line in Path('tasks.jsonl').read_text().splitlines()]
    assert data==make()
    m=llama_cpp.Llama(model_path=str(Path(folder)/MODELS[name]),n_ctx=512,n_threads=6,n_threads_batch=6,n_batch=512,verbose=False)
    def ids(t):return m.tokenize(t.encode(),add_bos=False,special=True)
    digits=[ids(d) for d in '1234']
    assert all(len(x)==1 for x in digits)
    prev=[]
    def score(text):
        nonlocal prev
        t=time.perf_counter()
        tokens=ids(wrap(name,text))
        common=0
        for x,y in zip(prev,tokens[:-1]):
            if x!=y:break
            common+=1
        m.n_tokens=common
        m.eval(tokens[common:])
        ptr=m._ctx.get_logits()
        scores=[float(ptr[x[0]]) for x in digits]
        assert all(math.isfinite(x) for x in scores)
        prev=tokens
        return dict(scores=scores,tokens=len(tokens),cached=common,seconds=time.perf_counter()-t)
    out=Path(name+'.jsonl')
    done=[json.loads(s)['id'] for s in out.read_text().splitlines()] if out.exists() else []
    assert done==[r['id'] for r in data[:len(done)]]
    for text in ['Reply with the digit 1.','Reply with the digit 2.','Reply with the digit 3.','Reply with the digit 4.']:
        s=score(text)['scores']
        print(text,s.index(max(s))+1,flush=True)
    with out.open('a') as f:
        for i,r in enumerate(data):
            if i<len(done):continue
            order=list(ROLES)
            random.Random(r['id']).shuffle(order)
            prefix=RULE+render(r)+'\n'
            start=time.process_time()
            calls={role:score(prefix+ROLES[role]) for role in order}
            rec=dict(id=r['id'],calls=calls,decisions=policy(r,calls),cpu=time.process_time()-start)
            f.write(json.dumps(rec)+'\n')
            f.flush()
            if i%10==0:print(i+1,sum(c['seconds'] for c in calls.values()),flush=True)


if __name__=='__main__':
    run(*sys.argv[1:])
