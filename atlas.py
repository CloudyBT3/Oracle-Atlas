"""Read-only Kalshi research. No orders or credentials."""
import json, time, urllib.request, urllib.parse, csv, os, argparse
from datetime import datetime, timezone
from decimal import Decimal, ROUND_CEILING
BASE = 'https://api.elections.kalshi.com/trade-api/v2'
def get(path, **params):
    url = BASE + path + '?' + urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent':'OracleAtlasResearch/1.0'}), timeout=15) as r:
        return json.load(r)
def fee(p):
    p = Decimal(str(p))/100
    return int((7*p*(1-p)).to_integral_value(rounding=ROUND_CEILING))
def book(data):
    b = data.get('orderbook_fp') or data.get('orderbook') or {}
    def side(s):
        levels = b.get(s+'_dollars'); scale = 100
        if levels is None: levels = b.get(s, []); scale = 1
        valid = [(float(Decimal(str(p))*scale), float(q)) for p,q in (levels or []) if float(q)>=1 and 0<Decimal(str(p))*scale<100]
        return max(valid, default=(None,0))
    return side('yes'), side('no')
def evaluate(y,n):
    if y[0] is None or n[0] is None: return None
    a,b = 100-n[0],100-y[0]
    return dict(yes_bid=y[0],no_bid=n[0],yes_ask=a,no_ask=b,yes_bid_size=y[1],no_bid_size=n[1],spread=a-y[0],pair_cost=a+b,pair_net=100-a-b-fee(a)-fee(b))
FIELDS=['timestamp','ticker','title','yes_bid','no_bid','yes_ask','no_ask','yes_bid_size','no_bid_size','spread','pair_cost','pair_net','status']
def scan(limit=10):
    limit = max(1,min(int(limit),100))
    data = get('/markets',status='open',limit=100,mve_filter='exclude')
    rows,errors = [],[]
    markets = sorted(data.get('markets',[]),key=lambda m:float(m.get('volume_24h_fp') or m.get('volume_24h') or 0),reverse=True)
    if not markets: errors.append('No open markets returned by API')
    for m in markets[:limit]:
        t=m.get('ticker','')
        try:
            result=evaluate(*book(get('/markets/'+urllib.parse.quote(t,safe='')+'/orderbook',depth=5)))
            if result is None:
                errors.append(f'{t}: No usable two-sided order book')
            else:
                rows.append(dict(timestamp=datetime.now(timezone.utc).isoformat(),ticker=t,title=m.get('title',''),**result,status='CHECK CROSSED BOOK' if result['spread']<0 else 'OBSERVED ONLY'))
        except Exception as e: errors.append(f'{t}: {e}')
        time.sleep(.2)
    return rows,errors
def append(rows,path='atlas_journal.csv'):
    if not rows:return
    exists=os.path.exists(path) and os.path.getsize(path)>0
    with open(path,'a',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS)
        if not exists:w.writeheader()
        w.writerows(rows)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--limit',type=int,default=30);a=p.parse_args();r,e=scan(a.limit);append(r);print(f'{len(r)} usable books; {len(e)} errors');print('\n'.join(e))
