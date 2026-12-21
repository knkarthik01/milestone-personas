"""Independent, balanced subtask probes on development rows."""
import csv, random, sys
from collections import defaultdict
from pathlib import Path


def probes():
    with open('../phase1/cases.csv') as f:
        rows = list(csv.DictReader(f))
    groups = defaultdict(list)
    for r in rows:
        groups[r['domain'], r['claim'], r['valid']].append(r)
    rng = random.Random(442)
    for key, group in sorted(groups.items()):
        for i, row in enumerate(rng.sample(group, 4)):
            x, y, z = (p.split('=')[1] for p in row['evidence'].split(', '))
            rides = row['domain']=='rides'
            ref = 'requested' if rides else 'Java'
            op = '>' if rides else '<'
            flag = i % 2
            truth = bool(int(row['valid'])) == bool(int(row['claim']))
            options = [y,z] if flag==0 else [z,y]
            yield row,'select',f"{row['evidence']}. Which is {ref}? A) {options[0]} B) {options[1]}. Answer A or B.",flag
            yield row,'compare',f'Is {x} {op} {y}? A) True B) False. Answer A or B.',int(not truth)
            yield row,'interpret',f"Fact: {truth}. Claim: {bool(int(row['claim']))}. Do they match? A) Yes B) No. Answer A or B.",1-int(row['valid'])
            yield row,'combined',f"{row['evidence']}. Claim: ({'current' if rides else 'Rust'} {op} {ref}) is {bool(int(row['claim']))}. Is it correct? A) Yes B) No. Answer A or B.",1-int(row['valid'])


if __name__=='__main__':
    import torch
    from transformers import AutoTokenizer, Qwen2ForCausalLM
    torch.set_num_threads(6)
    name=sys.argv[1] if len(sys.argv)>1 else 'Qwen/Qwen2.5-1.5B-Instruct'
    rev='989aa7980e4cf806f80c7fef2b1adb7bc71aa306'
    tok=AutoTokenizer.from_pretrained(name,revision=rev,padding_side='left')
    m=Qwen2ForCausalLM.from_pretrained(name,revision=rev,torch_dtype=torch.float32).eval()
    ids=[tok.encode(k,add_special_tokens=False) for k in 'AB']
    assert all(len(i)==1 for i in ids)
    w=m.lm_head.weight.detach()[[i[0] for i in ids]]
    with torch.inference_mode(),open('probe-q15.csv','x',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['domain','key','stage','expected','chosen','A_minus_B'])
        data=sorted(probes(),key=lambda x:len(x[2]))
        for i in range(0,len(data),16):
            batch=data[i:i+16]
            x=tok([tok.apply_chat_template([dict(role='user',content=r[2])],tokenize=False,add_generation_prompt=True) for r in batch],return_tensors='pt',padding=True)
            logits=m.model(**x,use_cache=False).last_hidden_state[:,-1]@w.T
            assert torch.isfinite(logits).all()
            for (row,stage,_,gold),margin in zip(batch,(logits[:,0]-logits[:,1]).tolist()):
                writer.writerow([row['domain'],row['key'],stage,'AB'[gold],'AB'[margin<0],margin])
            f.flush()
            print(i+len(batch),flush=True)
