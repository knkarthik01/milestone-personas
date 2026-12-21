"""Print the first observed trade-offs in fixed manifest order."""
from report import check_manifest, read
from cases import render
from evaluate import choice


def show(name,tasks):
    data=read(name,tasks)
    print('## '+name+'\n')
    examples=[
        ('A mistaken approval stopped by the verifier',lambda d,f:d['C'] and not d['D'] and f!='ok'),
        ('A problem that passed every check',lambda d,f:d['D'] and f!='ok'),
        ('A valid case blocked by a specialist',lambda d,f:d['B'] and not d['C'] and f=='ok')]
    for title,condition in examples:
        found=[(r,x) for r,x in zip(tasks,data) if condition(x['decisions'],r['fault'])]
        print(f'### {title} ({len(found)} cases)\n')
        if not found:
            print('None in this run.\n')
            continue
        r,x=found[0]
        print('Case '+r['id']+'\n')
        for line in render(r).splitlines():
            print('> '+line+'  ')
        print('\nReference outcome — '+{'ok':'approve','bad1':'hold for E1','bad2':'hold for E2',
                                     'missing1':'missing E1','missing2':'missing E2'}[r['fault']]+'.\n')
        print('| Reviewer | Decision |\n|---|---|')
        for role,seed in [('direct',0),('step',0),('analyst',1),('operator',2)]:
            picked=choice(x['calls'][role]['scores'],r['id']+'-'+str(seed))
            print('| '+role+' | '+['','approve','hold for E1','hold for E2','hold for missing evidence'][picked]+' |')
        print()


if __name__=='__main__':
    print('# Where the policies disagree\n')
    print('The first example in fixed manifest order for each outcome appears below. The same case can illustrate more than one model. These are synthetic cases and every explanation is a constrained response code.\n')
    tasks=check_manifest()
    for m in ['llama','qwen']:show(m,tasks)
