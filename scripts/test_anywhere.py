#!/usr/bin/env python3
"""Independent check of pipeline-anywhere-core.js. Every design is recomputed here from the ground profile, with this file's own hydraulics:
friction by Colebrook-White (iterated), heads, pressures at every point, powers, cost; a brute-force search confirms the station layout is the cheapest."""
import json, math, subprocess, sys, itertools, os
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); G=9.80665; RHO=998.2; NU=1.004e-6
prof=json.load(open(R+'/specs/anywhere/profiles.json'))
def dist(a,b):
    p=math.pi/180; h=math.sin((b[0]-a[0])*p/2)**2+math.cos(a[0]*p)*math.cos(b[0]*p)*math.sin((b[1]-a[1])*p/2)**2; return 12742017.6*math.asin(math.sqrt(h))
shipped={}
for k,g in json.load(open(R+'/pipeline-anywhere-examples.json')).items():
    a,b=[tuple(map(float,q.split(','))) for q in k.split(';')]; L=dist(a,b); shipped[k]={'x':[L*i/(len(g)-1) for i in range(len(g))],'g':g}
JS="const C=require('%s/pipeline-anywhere-core.js');const j=JSON.parse(require('fs').readFileSync(0));console.log(JSON.stringify(j.map(c=>{const d=C.design(c.p,c.o);return d&&Object.assign(d,{chainCost:C.chain(c.p.x,c.p.g,d.q,d.dn/1000,d.pn,d.price).cost,mains:d.reaches.filter(r=>r.pumped).map(r=>C.main(c.p,d,r,0))})})))"%R
def js(cases): return json.loads(subprocess.run(['node','-e',JS],input=json.dumps(cases),capture_output=True,text=True,check=True).stdout)
def grad(q,D,e=0.0005):
    v=q/(math.pi*D*D/4); re=max(v*D/NU,4000); f=0.02
    for _ in range(60): f=(-2*math.log10(e/(3.7*D)+2.51/(re*math.sqrt(f))))**-2
    return f/D*v*v/(2*G)
bad=[]; n=0
def ok(c,m):
    global n; n+=1
    if not c: bad.append(m)
cases=[]; tags=[]
for k,p in {**prof,**shipped}.items():
    for pop in (20000,200000,1000000,3000000):
        cases.append({'p':p,'o':{'Q':pop*.25/86400,'price':.08}}); tags.append(f'{k} {pop}')
for (tag,c,d) in zip(tags,cases,js(cases)):
    if d is None: ok(False,tag+': no design'); continue
    x,g=c['p']['x'],c['p']['g']; Q=c['o']['Q']; q=Q/d['lines']; D=d['dn']/1000; S=grad(q,D); Pmax=d['pn']*1e5/(RHO*G)*.8
    ok(d['v']<=2.5+1e-9 and d['v']>=.5,f'{tag} speed {d["v"]:.2f}'); ok(d['dn']*d['pn']<=120000,tag+' wall'); ok(abs(d['S']/S-1)<.02,f'{tag} friction {d["S"]:.6f} v {S:.6f}'); ok(abs(d['v']-q/(math.pi*D*D/4))<1e-9,tag+' velocity')
    S=d['S']; H=0; end=0
    for r in d['reaches']:
        a,b=r['a'],r['b']; ok(a==end,tag+' chain broken'); end=b; W0=g[a]+3; ok(abs(r['W0']-W0)<1e-6,tag+' suction level')
        top=W0+r['H'] if r['pumped'] else W0; H+=r['H']; L=x[b]-x[a]
        if r['pumped']: ok(abs(top-S*L-r['W1'])<1e-6,tag+' head balance'); ok(g[b]+3-1e-6<=r['W1']<=g[b]+25+1e-6,tag+' delivery tank level')
        else: ok(top-S*L>=g[b]+3-1e-6,tag+' gravity reach does not arrive')
        ok(L<=160000+1 or b==a+1,tag+' reach length')
        for i in range(a,b+1):
            z=g[i]-1.5; h=top-S*(x[i]-x[a]); s=x[i]-x[a]
            if a<i<b: ok(h-z>=(3 if not r['pumped'] else 5 if s<1000 else 10)-1e-6,f'{tag} low pressure {h-z:.1f} at {x[i]:.0f}')
            ok(h-z<=Pmax+1e-6,f'{tag} high pressure {h-z:.0f} at {x[i]:.0f}')
            if not r['pumped']: ok(W0-z<=Pmax+1e-6,tag+' static pressure on a closed gravity reach')
    ok(end==len(x)-1,tag+' does not reach the end'); ok(abs(H-d['H'])<1e-6,tag+' total head')
    kw=RHO*G*Q*H/.8/.95/1000; ok(abs(kw-d['kW'])<1e-6*max(1,kw),tag+' power'); ok(abs(d['costYear']-kw*8760*.08)<1e-3*max(1,kw),tag+' cost'); ok(abs(d['perM3']-RHO*G*H/.76/3.6e6)<1e-9,tag+' kWh/m3')
    for r,m in zip([r for r in d['reaches'] if r['pumped']],d['mains']):
        ok(abs(m['hd']-(m['res']-m['sump']+S*r['L']))<0.3,tag+' My Project duty head'); ok(m['prof'][0][0]==0 and abs(m['prof'][-1][0]-r['L'])<=1,tag+' My Project length')
        for i in range(r['a'],r['b']+1):   # thinned long section stays within 1.1 m of the ground
            s=x[i]-r['x0']; P=m['prof']; k=next((k for k in range(len(P)-1) if s<=P[k+1][0]+1),len(P)-2); z=P[k][1]+(P[k+1][1]-P[k][1])*(s-P[k][0])/(P[k+1][0]-P[k][0]); ok(abs(z-(g[i]-1.5))<1.1+.001*abs(s),tag+' thinned section')
# brute force: every possible set of tanks on short profiles
def brute(x,g,q,D,pn,price):
    n=len(x); S=grad_js(q,D); Pm=pn*1e5/(RHO*G)*.8; crf=.08*1.08**30/(1.08**30-1); per=crf*1.7*D*1000*(1+pn/100); best=math.inf
    def reach(a,b):
        W0=g[a]+3; L=x[b]-x[a]
        def fit(top,grav=0):
            for i in range(a,b+1):
                h=top-S*(x[i]-x[a])-(g[i]-1.5)
                if a<i<b and h<(3 if grav else 5 if x[i]-x[a]<1000 else 10)-1e-9: return 1
            return 0
        if W0-S*L>=g[b]+3 and not fit(W0,1): return per*2000 if max(W0-z+1.5 for z in g[a:b+1])<=Pm else None
        W1=g[b]+3
        if b-a>1: W1=max(W1,max(g[a+1:b])-1.5+10,max(g[i]-1.5+(5 if x[i]-x[a]<1000 else 10)+S*(x[i]-x[a]) for i in range(a+1,b))-S*L)
        top=W1+S*L
        if W1-g[b]>25 or top<=W0 or max(top-S*(x[i]-x[a])-g[i]+1.5 for i in range(a,b+1))>Pm: return None
        return per*30000+RHO*G*q*(top-W0)/.76/1000*(8760*price+crf*1500)
    C={(a,b):reach(a,b) for a in range(n) for b in range(a+1,n)}
    for k in range(n-1):
        for mid in itertools.combinations(range(1,n-1),k):
            c=[0,*mid,n-1]; t=0
            for a,b in zip(c,c[1:]):
                e=C[a,b]
                if e is None: t=math.inf; break
                t+=e+per*(x[b]-x[a])
            best=min(best,t)
    return best
def grad_js(q,D):
    v=q/(math.pi*D*D/4); l=math.log10(.0005/(3.7*D)+5.74/max(v*D/NU,4000)**.9); return .25/l**2/D*v*v/(2*G)
small=[]
for k,p in prof.items():
    ix=[round(i*(len(p['x'])-1)/11) for i in range(12)]; small.append({'p':{'x':[p['x'][i]*.4 for i in ix],'g':[p['g'][i]*.6 for i in ix]},'o':{'Q':.6,'price':.08}})
for k,c,d in zip(prof,small,js(small)):
    if d is None:   # the page says no design: brute force must find none either
        ok(all(brute(c['p']['x'],c['p']['g'],.6,D,63,.08)==math.inf for D in (.6,.7,.8,1.0,1.2)),k+' small: a design exists'); continue
    t=brute(c['p']['x'],c['p']['g'],d['q'],d['dn']/1000,d['pn'],.08); ok(abs(t/d['chainCost']-1)<1e-6,f'{k} not the cheapest layout: {d["chainCost"]:.0f} v {t:.0f}')
# two real schemes, as reported in the press: Ras Al Khair to Riyadh (481 km, 2 x 72 inch, 1 Mm3/day, 3 stations), Disi to Amman (325 km, 100 Mm3/year, 800 m of lift, 2 x 18 MVA)
def line(L,p):
    out={'x':[],'g':[]}
    for i in range(501):
        s=i/500; a,b=next((a,b) for a,b in zip(p,p[1:]) if s<=b[0]); out['x'].append(L*s); out['g'].append(a[1]+(b[1]-a[1])*(s-a[0])/(b[0]-a[0]))
    return out
rak,disi=js([{'p':line(481e3,[[0,5],[.55,430],[1,620]]),'o':{'Q':1e6/86400}},{'p':line(325e3,[[0,830],[.35,1150],[.7,750],[1,1000]]),'o':{'Q':100e6/365/86400}}])
ok(rak['lines']==2 and 1600<=rak['dn']<=2000 and 3<=rak['stations']<=5,'Ras Al Khair to Riyadh'); ok(disi['lines']==1 and 1400<=disi['dn']<=1800 and 2<=disi['stations']<=3 and 20000<disi['kW']<36000,'Disi to Amman')
print(f'{n-len(bad)} of {n} Pipeline Anywhere checks pass'); [print('  FAIL',b) for b in bad[:20]]; sys.exit(bool(bad))
