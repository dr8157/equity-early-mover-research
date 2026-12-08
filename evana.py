import pandas as pd,numpy as np
ev=pd.read_pickle('evfeat.pkl')
F=['rv','prev_dayvol_ratio','v_trend','rv_cum','first_rng','first_body','first_closeloc','avg_rng','range_exp','gap','chg_now','hi1030','vwap_dist','pull_from_hi','mom60','green','prev_ret','ret5','ret20','dist_h60','dist_h10','supply_above','maxret120','circ60','avgturn','logprice','mkt','peer']
def auc(y,v):
    ok=np.isfinite(v); y=np.asarray(y)[ok]; v=np.asarray(v,float)[ok]
    if y.sum()<5 or y.sum()==len(y): return np.nan
    r=pd.Series(v).rank().values; n1=y.sum(); n0=len(y)-n1; return (r[y==1].sum()-n1*(n1+1)/2)/(n1*n0)
tr=ev[ev.yr<=2025]; te=ev[ev.yr==2026]
rows=[]
for f in F:
    r={'feat':f}
    for y in ('y10','y19'):
        r[y+'_train']=auc(tr[y],tr[f]); r[y+'_test']=auc(te[y],te[f])
    rows.append(r)
R=pd.DataFrame(rows).set_index('feat').round(3); print(R.to_string())
print('base rates train/test: y10',round(tr.y10.mean(),3),round(te.y10.mean(),3),' y19',round(tr.y19.mean(),4),round(te.y19.mean(),4))
# lift tables for the strongest
for f in ('maxret120','circ60','prev_dayvol_ratio','rv','supply_above','first_rng'):
    for nm,dd in (('train',tr),('test',te)):
        q=pd.qcut(dd[f].rank(method='first'),5,labels=False); g=dd.groupby(q).agg(n=('y10','size'),y10=('y10','mean'),y19=('y19','mean'))
        print(f,nm,'quintile y10:',[round(v,3) for v in g.y10],' y19:',[round(v,4) for v in g.y19])
