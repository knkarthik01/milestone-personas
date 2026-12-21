"""Paired polarity diagnostic. Run from the phase1 directory."""
import argparse
import csv
import time
from pathlib import Path
from decimal import Decimal

REVS = {'0.5B': '7ae557604adf67be50417f59c2c2f167def9a775',
        '1.5B': '989aa7980e4cf806f80c7fef2b1adb7bc71aa306'}


def valid(row):
    data = dict(item.split('=') for item in row['evidence'].split(', '))
    if row['domain'] == 'rides':
        truth = Decimal(data['current']) > Decimal(data['requested'])
    elif row['domain'] == 'runtime':
        truth = Decimal(data['Rust']) < Decimal(data['Java'])
    else:
        raise ValueError(row)
    return int(truth == bool(int(row['claim'])))


def prompt(row, reverse):
    predicate = 'current > requested' if row['domain'] == 'rides' else 'Rust < Java'
    question = 'incorrect' if reverse else 'correct'
    return (f"Data: {row['evidence']}.\nClaim: ({predicate}) is {bool(int(row['claim']))}.\n"
            f"Is the claim {question}? Answer Yes or No.")


def load_cases():
    with open('cases.csv', newline='') as source:
        rows = list(csv.DictReader(source))
    assert len(rows) == len({(r['domain'], r['key']) for r in rows}) == 128
    assert all(valid(r) == int(r['valid']) for r in rows)
    return rows


def main():
    import torch
    from transformers import AutoTokenizer, Qwen2ForCausalLM
    parser = argparse.ArgumentParser()
    parser.add_argument('size', choices=REVS)
    parser.add_argument('--local')
    args = parser.parse_args()
    rows = load_cases()
    torch.set_num_threads(6)
    source = args.local or f'Qwen/Qwen2.5-{args.size}-Instruct'
    rev = REVS[args.size]
    tok = AutoTokenizer.from_pretrained(source, revision=rev, padding_side='left')
    model = Qwen2ForCausalLM.from_pretrained(source, revision=rev, torch_dtype=torch.float32).eval()
    assert model.config.hidden_size == {'0.5B': 896, '1.5B': 1536}[args.size]
    ids = [tok.encode(word, add_special_tokens=False) for word in ('No', 'Yes')]
    assert all(len(x) == 1 for x in ids)
    weights = model.lm_head.weight.detach()[[x[0] for x in ids]]
    with torch.inference_mode(), Path(f'paired-{args.size}.csv').open('x', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['domain', 'key', 'valid', 'correct_margin', 'incorrect_margin',
                         'tokens', 'batch', 'batch_seconds'])
        for start in range(0, len(rows), 8):
            batch = rows[start:start+8]
            texts = [tok.apply_chat_template([dict(role='user', content=prompt(r, reverse))],
                     tokenize=False, add_generation_prompt=True) for r in batch for reverse in (False, True)]
            x = tok(texts, return_tensors='pt', padding=True)
            t = time.perf_counter()
            logits = model.model(**x, use_cache=False).last_hidden_state[:, -1] @ weights.T
            elapsed = time.perf_counter() - t
            assert torch.isfinite(logits).all()
            margins = (logits[:, 1] - logits[:, 0]).reshape(-1, 2).tolist()
            counts = x.attention_mask.sum(1).reshape(-1, 2).sum(1).tolist()
            for r, scores, n in zip(batch, margins, counts):
                writer.writerow([r['domain'], r['key'], valid(r), *scores, n, start//8, elapsed])
            out.flush()
            print(start+len(batch), round(elapsed, 2), flush=True)


if __name__ == '__main__':
    main()
