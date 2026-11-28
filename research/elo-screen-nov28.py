"""Fixed opponent-strength challenger; no November 22+ selection outcomes.
Monthly refits, earlier-day features. Actual historical starters are optimistic.
These periods were previously inspected; exploratory evidence, not live ROI.
"""
import importlib.util,sys,json,math
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts'))
import v4_model as M
def mod(name,path):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
W=mod('walk',ROOT/'research/walkforward-nov21.py');U=mod('grid',ROOT/'research/uncertainty-nov23.py')
rows=[r for r in M.load_history()if r['date']<'2026-11-22']
Old=M.State;cols=list(M.FEATS);oldx=M.xrow;metrics={};out={'cutoff':'2026-11-21','candidates':{}}
for K in [None,10.,20.]:
 class Elo(Old):
  def __init__(self,*a,**kw):super().__init__(*a,**kw);self.elo={}
  def new_season(self,se):
   if self.season is not None and se!=self.season:self.elo={t:.5*v for t,v in self.elo.items()}
   super().new_season(se)
  def features(self,date,away,home,gk_a,gk_h,prev_games=()):
   f=super().features(date,away,home,gk_a,gk_h,prev_games)
   delta=(self.elo.get(M.SAME.get(home,home),0)-self.elo.get(M.SAME.get(away,away),0))/400
   f['elo_a']=-delta;f['elo_h']=delta;return f
  def update(self,r):
   a,h=[M.SAME.get(r[s],r[s])for s in ['away','home']]
   expected=1/(1+10**(-(self.elo.get(h,0)-self.elo.get(a,0)+35)/400))
   change=(K or 0)*(int(r['h']>r['a'])-expected)
   self.elo[a]=self.elo.get(a,0)-change;self.elo[h]=self.elo.get(h,0)+change
   super().update(r)
 if K:
  M.State=Elo;M.FEATS=cols+['elo'];M.xrow=lambda f,side:oldx(f,side)+[f['elo_'+side]]
 try:pred=W.walk(rows,M.HP,M.FEATS,M.FIRST_SEASON)
 finally:M.State=Old;M.FEATS=cols;M.xrow=oldx
 seasons,values,clipped=U.evaluate(pred,0,0)
 name='baseline'if K is None else'elo'+str(int(K));metrics[name]=values
 periods={}
 for season in sorted(set(seasons)):
  mask=seasons==season;d=values[mask]-metrics['baseline'][mask]
  periods[str(season)]={'n':int(mask.sum()),'metrics':values[mask].mean(axis=0).tolist(),'delta':d.mean(axis=0).tolist(),'paired_se':(d.std(axis=0,ddof=1)/sum(mask)**.5).tolist()}
 out['candidates'][name]={'K':K,'home_elo':35,'season_carry':.5,'periods':periods,'clipped_fraction':clipped}
 print(name,periods,flush=True)
dev=seasons<20252026;chosen=min(metrics,key=lambda k:metrics[k][dev,0].mean())
mask=seasons==20252026;d=metrics[chosen][mask]-metrics['baseline'][mask]
out['selected']=chosen;out['confirmation_delta']=d.mean(axis=0).tolist();out['confirmation_paired_se']=(d.std(axis=0,ddof=1)/sum(mask)**.5).tolist()
out['promote']=bool(chosen!='baseline'and d[:,0].mean()<-1.96*d[:,0].std(ddof=1)/sum(mask)**.5 and d[:,1].mean()<=0 and d[:,3].mean()<=0)
(ROOT/'research/elo-screen-nov28.json').write_text(json.dumps(out,indent=2)+'\n');print('SELECTED',chosen,'PROMOTE',out['promote'])
