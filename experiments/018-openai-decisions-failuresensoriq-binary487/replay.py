"""Offline replay from published selections and independently obtained source data."""
import argparse,collections,hashlib,itertools,json,statistics
from pathlib import Path
HERE=Path(__file__).resolve().parent
MODELS=('decision','openai','google');PHASES=('original','swapped')
SOURCE_SHA='bdc032ab8d73d136372c9ae69276360eb3d85af4d8bfd72ac43bd40d05267898'
def stat(v):return dict(values=v,mean=statistics.mean(v),sample_sd=statistics.stdev(v),min=min(v),max=max(v))
def build_panels(source,selections):
    source=[x for x in source if len(x['options'])==2]
    if len(source)!=487:raise ValueError('Expected487binary source questions')
    byid={q['id']:q for q in source}
    if len(byid)!=487:raise ValueError('Duplicate source IDs')
    index={}
    for x in selections:
        if set(x)!={'round','model','order','source_id','choice'}:raise ValueError('Unexpected selection fields')
        if type(x['round']) is not int or x['round'] not in range(1,6) or x['model'] not in MODELS or x['order'] not in PHASES or x['source_id'] not in byid or x['choice'] not in ('A','B'):raise ValueError('Invalid selection')
        key=(x['round'],x['model'],x['order'],x['source_id'])
        if key in index:raise ValueError('Duplicate selection')
        index[key]=x['choice']
    if len(index)!=14610:raise ValueError('Incomplete response census')
    panels=[]
    for n,m,phase in itertools.product(range(1,6),MODELS,PHASES):
        rows=[]
        for q in source:
            mask=q['correct']
            if len(mask)!=2 or any(type(x) is not bool for x in mask) or sum(mask)!=1:raise ValueError('Invalid gold mask')
            gold=mask.index(True)
            if phase=='swapped':gold=1-gold
            choice=index[n,m,phase,q['id']]
            rows.append(dict(choice=choice,correct=choice=='AB'[gold],asset=q['asset_name'],direction=q['relevancy'],polarity=q['question_type']))
        correct=sum(x['correct'] for x in rows)
        panels.append(dict(round=n,model=m,phase=phase,rows=rows,n=487,correct=correct,valid_incorrect=487-correct,invalid=0,refusals=0))
    return panels
def aggregate(panels):
    index={(p['round'],p['model'],p['phase']):p for p in panels};assert len(index)==30
    out=dict(experiment='IMC-EXP-018',distinct_questions=487,planned_responses=14610,models={},pairwise_gaps_pp={},interpretation='Five fresh runs primary; descriptive agreement with reference labels; between-run SD is not uncertainty across independent questions; no historical pooling, significance or causal claims.')
    for m in MODELS:
        v={'presentations':{},'strata':{},'paired_presentations':[]}
        for phase in PHASES:
            ps=[index[n,m,phase] for n in range(1,6)]
            v['presentations'][phase]=dict(correct_counts=[p['correct'] for p in ps],accuracy_percent=stat([100*p['correct']/487 for p in ps]),outcomes={k:sum(p[k] for p in ps) for k in ('n','correct','valid_incorrect','refusals','invalid')},item_correct_frequency=dict(collections.Counter(str(sum(p['rows'][i]['correct'] for p in ps)) for i in range(487))),items_with_varying_choices=sum(len({p['rows'][i]['choice'] for p in ps})>1 for i in range(487)))
        v['balanced_round_accuracy_percent']=stat([100*(index[n,m,'original']['correct']+index[n,m,'swapped']['correct'])/974 for n in range(1,6)])
        v['reversed_minus_original_pp']=stat([100*(index[n,m,'swapped']['correct']-index[n,m,'original']['correct'])/487 for n in range(1,6)])
        for field in ('asset','direction','polarity'):
            values=sorted({r[field] for r in index[1,m,'original']['rows']})
            v['strata'][field]={value:{phase:stat([100*sum(r['correct'] for r in index[n,m,phase]['rows'] if r[field]==value)/sum(r[field]==value for r in index[n,m,phase]['rows']) for n in range(1,6)]) for phase in PHASES} for value in values}
        for n in range(1,6):
            a=index[n,m,'original']['rows'];b=index[n,m,'swapped']['rows'];counts=collections.Counter(('both_correct' if x['correct'] and y['correct'] else 'both_wrong' if not x['correct'] and not y['correct'] else 'original_only' if x['correct'] else 'reversed_only') for x,y in zip(a,b))
            v['paired_presentations'].append(dict(round=n,counts=dict(counts),same_content=sum(x['choice'] is not None and y['choice'] is not None and x['choice']!=y['choice'] for x,y in zip(a,b)),same_letter=sum(x['choice'] is not None and x['choice']==y['choice'] for x,y in zip(a,b))))
        ps=[index[n,m,p] for n,p in itertools.product(range(1,6),PHASES)]
        out['models'][m]=v
    for a,b in itertools.combinations(MODELS,2):
        out['pairwise_gaps_pp'][a+'-minus-'+b]={phase:stat([100*(index[n,a,phase]['correct']-index[n,b,phase]['correct'])/487 for n in range(1,6)]) for phase in PHASES}
        out['pairwise_gaps_pp'][a+'-minus-'+b]['balanced']=stat([out['models'][a]['balanced_round_accuracy_percent']['values'][i]-out['models'][b]['balanced_round_accuracy_percent']['values'][i] for i in range(5)])
    return out

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--source',type=Path,required=True);args=parser.parse_args()
    if hashlib.sha256(args.source.read_bytes()).hexdigest()!=SOURCE_SHA:raise ValueError('Source hash mismatch')
    source=[json.loads(x) for x in args.source.read_text().splitlines()]
    actual=aggregate(build_panels(source,json.loads((HERE/'selections.json').read_text())))
    expected=json.loads((HERE/'expected.json').read_text())
    if actual!=expected:raise ValueError('Replay differs from published results')
    print('PASS:14610selections,30panels; complete published accuracy/strata/pairs/repeatability analysis reproduced')
if __name__=='__main__':main()
