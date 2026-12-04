import json, math, os, sys, statistics
from pathlib import Path

def rank(data):
    games=data['games']
    drift=statistics.median((sum(g['daily_visits'][-4:])+1)/(sum(g['daily_visits'][:4])+1) for g in games if g['days_since_release']>=14)
    picks=[]
    if drift<.86: return []
    for g in games:
        if g['visits']>=25000: continue
        a=g['daily_visits'][-min(len(g['daily_visits']),g['days_since_release']):]
        n=len(a); recent=sum(a[-3:])/min(3,n)
        if n>=6:
            growth=math.log((sum(a[-3:])+3)/(sum(a[:3])+3))/(n-3)
        else: growth=0.025
        growth=max(-.1,min(.19,growth))
        quality=max(.5,min(1.6,.7+g['favorites']/max(1,g['visits'])*4+g['avg_session_min']*.012))
        projection=recent*30*math.exp(growth*20)*quality/(100000-g['visits'])
        if n>=6 and max(a)>statistics.median(a)*4 and max((a[i]+1)/(a[i-1]+1) for i in range(1,n))>2.5: projection*=.01
        if drift<.78: projection*=.45
        if projection>2.2: picks.append((-projection,g['id']))
    return [x[1] for x in sorted(picks)[:10]]

def solve(data):
    try: return {'ranked':rank(data)}
    except Exception: return {'ranked':[]}

def main():
    files=sorted(Path(os.environ.get('MAKEFUN_INPUT_DIR','/input')).glob('*.in'))
    if files:
        p=files[0]
        try: answer=solve(json.loads(p.read_text()))
        except Exception: answer={'ranked':[]}
        out=Path(os.environ.get('MAKEFUN_OUTPUT_DIR','/output'));out.mkdir(parents=True,exist_ok=True)
        (out/(p.stem+'.out')).write_text(json.dumps(answer,separators=(',',':'))+'\n')
    else:
        try: answer=solve(json.load(sys.stdin))
        except Exception: answer={'ranked':[]}
        print(json.dumps(answer,separators=(',',':')))
if __name__=='__main__': main()
