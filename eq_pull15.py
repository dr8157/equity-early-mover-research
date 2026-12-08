import json,os,time,sys,urllib.parse,urllib.request,urllib.error,datetime as dt,threading
sys.path.insert(0,'/tmp/gr/work'); import gtoken
from concurrent.futures import ThreadPoolExecutor
TOK=[open('/tmp/gr/.env').read().split('=',1)[1].strip(),time.time()]; LK=threading.Lock(); NEXT=[0.0]; GAP=float(os.environ.get('GAP','0.25'))
def hdr():
    if time.time()-TOK[1]>3000:
        with LK:
            if time.time()-TOK[1]>3000:
                try:TOK[0]=gtoken.refresh();TOK[1]=time.time()
                except Exception:pass
    return {"Authorization":"Bearer "+TOK[0],"X-API-VERSION":"1.0","Accept":"application/json"}
def get(url):
    for a in range(10):
        with LK:                                   # global pacing: one request every GAP seconds
            w=NEXT[0]-time.time(); NEXT[0]=max(NEXT[0],time.time())+GAP
        if w>0:time.sleep(w)
        try:return json.loads(urllib.request.urlopen(urllib.request.Request(url,headers=hdr()),timeout=60).read())
        except urllib.error.HTTPError as e:
            if e.code in(400,404):return {'ERR':e.read()[:150].decode()}
            time.sleep(min(30,2**a))
        except Exception:time.sleep(min(30,2**a))
    return {'ERR':'fail'}
SYMS=[x.strip() for x in open('/home/user/m-pattern-alerts/universe.txt') if x.strip() and x.strip() not in ('NIFTY','BANKNIFTY','SENSEX')]
END=dt.date(2026,11,30)
def job(sym):
    of=f'/tmp/gr/eq15/{sym}.json'
    if os.path.exists(of):return sym,'skip'
    out=[];d=dt.date(2024,7,1);bad=0
    while d<=END:
        e=min(d+dt.timedelta(days=88),END)
        r=get("https://api.groww.in/v1/historical/candles?"+urllib.parse.urlencode(dict(exchange='NSE',segment='CASH',groww_symbol='NSE-'+sym,start_time=f'{d} 09:15:00',end_time=f'{e} 15:30:00',candle_interval='15minute')))
        if 'ERR' in r and 'GA001' not in r['ERR']: bad+=1
        out+=(r.get('payload') or {}).get('candles') or [];d=e+dt.timedelta(days=1)
    if bad: return sym,f'bad{bad} NOT SAVED'
    json.dump(out,open(of,'w'));return sym,f'{len(out)} ok'
if __name__=="__main__":
    t0=time.time()
    with ThreadPoolExecutor(6) as ex:
        for i,(s,m) in enumerate(ex.map(job,SYMS)):
            if i%10==0 or 'bad' in m:print(i,s,m,int(time.time()-t0),'s',flush=True)
    print('DONE',flush=True)
