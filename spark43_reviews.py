"""Check and replay recorded reviews without simulating human decisions."""
from pathlib import Path
from statistics import mean
from review import assess, check, load

root = Path(__file__).resolve().parent


def run():
    plan = check(load(root / 'spark43-plan.json'))
    data = load(root / 'spark43-reviews.json')
    print(plan['intent'], data['run'], sep='\n')
    print('Retrospective AI reviews of one experiment. No decisions recorded.')
    for step, item in zip(plan['steps'], data['milestones'], strict=True):
        reviews = item['reviews']
        holds = assess(plan['personas'], item['evidence'], reviews)
        average = mean(r['score'] for r in reviews.values())
        print(f"\n{step['title']} ({average:.1f}/10)")
        for role, r in reviews.items():
            print(f"{role} {r['score']}/10  {r['finding']}  Evidence: {r['quote']!r}")
            print("Next:", r['next'])
        print('Hold for ' + ', '.join(holds) if holds else 'Ready for human review')


if __name__ == '__main__':
    run()
