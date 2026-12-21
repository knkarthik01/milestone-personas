"""Single-digit control with reversed ordering and reversed question."""
import argparse
import csv
import itertools
from pathlib import Path
from paired import REVS


def controls():
    for a, b in [(1, 9), (2, 8), (3, 7), (4, 6), (1, 2), (4, 5), (7, 8), (8, 9)]:
        for (x, y), larger in itertools.product([(a, b), (b, a)], [True, False]):
            question = 'larger' if larger else 'smaller'
            text = f'Which number is {question}, {x} or {y}? Answer with one digit.'
            yield x, y, question, max(x, y) if larger else min(x, y), text


def main():
    import torch
    from transformers import AutoTokenizer, Qwen2ForCausalLM
    parser = argparse.ArgumentParser()
    parser.add_argument('size', choices=REVS)
    parser.add_argument('--local')
    args = parser.parse_args()
    torch.set_num_threads(6)
    source = args.local or f'Qwen/Qwen2.5-{args.size}-Instruct'
    tok = AutoTokenizer.from_pretrained(source, revision=REVS[args.size], padding_side='left')
    model = Qwen2ForCausalLM.from_pretrained(source, revision=REVS[args.size], torch_dtype=torch.float32).eval()
    assert model.config.hidden_size == {'0.5B': 896, '1.5B': 1536}[args.size]
    data = list(controls())
    ids = [tok.encode(str(x), add_special_tokens=False) for x in range(10)]
    assert all(len(x) == 1 for x in ids)
    weights = model.lm_head.weight.detach()[[x[0] for x in ids]]
    with torch.inference_mode(), Path(f'control-{args.size}.csv').open('x', newline='') as out:
        writer = csv.writer(out)
        writer.writerow(['first', 'second', 'question', 'gold', 'choice', 'first_minus_second'])
        texts = [tok.apply_chat_template([dict(role='user', content=r[-1])],
                 tokenize=False, add_generation_prompt=True) for r in data]
        batch = tok(texts, return_tensors='pt', padding=True)
        logits = model.model(**batch, use_cache=False).last_hidden_state[:, -1] @ weights.T
        assert torch.isfinite(logits).all()
        for (x, y, question, gold, _), scores in zip(data, logits):
            margin = float(scores[x] - scores[y])
            writer.writerow([x, y, question, gold, x if margin > 0 else y, margin])


if __name__ == '__main__':
    main()
