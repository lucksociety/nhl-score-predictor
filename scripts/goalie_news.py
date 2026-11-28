"""Reconcile public RotoWire starter news with ESPN's probable goalie.

Only a uniquely roster-matched, explicitly Confirmed report can replace a
different ESPN expected starter. Source agreement is not invented and a
conflicting pair of confirmations requires reconciliation before betting.
"""
import datetime as dt
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from zoneinfo import ZoneInfo

URL='https://www.rotowire.com/hockey/tables/projected-goalies.php'
ALIASES={'MON':'MTL','LAS':'VGK','TAM':'TBL','NAS':'NSH','WAS':'WSH','LA':'LAK','NJ':'NJD','SJ':'SJS','UTAH':'UTA'}
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s or '').casefold() if c.isalnum())
def parse(body):
    if not isinstance(body,list) or len(body)>40:raise ValueError('Starter news feed unavailable or invalid')
    out={}
    for row in body:
        if not isinstance(row,dict):raise ValueError('Invalid starter news row')
        away,home=[ALIASES.get(str(row.get(k,'')).upper(),str(row.get(k,'')).upper())for k in ['visitteam','hometeam']]
        if not away or not home or away==home:raise ValueError('Invalid starter news matchup')
        key=(away,home)
        if key in out:raise ValueError('Duplicate starter news matchup')
        sides={}
        for side,prefix in [('away','visit'),('home','home')]:
            name=row.get(prefix+'Player');status=str(row.get(prefix+'Status','')).casefold()
            if status not in ('confirmed','expected','unknown'):
                raise ValueError('Unknown starter news status')
            if name and status!='unknown':sides[side]={'name':str(name),'status':status.title()}
        out[key]=sides
    return out

def reconcile(game,reports,url,checked):
    context=game.setdefault('availability',{})
    evidence={'checkedAt':checked,'source':'RotoWire starting goalies','url':url,'status':'available','sides':{}}
    context['goalieNews']=evidence
    for side,report in reports.items():
        roster=((context.get('sides')or{}).get(side)or{}).get('roster')
        matches=[p for p in roster or [] if p.get('position')=='G' and norm(p.get('name'))==norm(report['name']) and isinstance(p.get('id'),int)]
        item={**report,'resolution':'unresolved roster identity'};evidence['sides'][side]=item
        if len(matches)!=1:
            if report['status']=='Confirmed':
                context.setdefault('problems',[]).append(f"{game[side]} confirmed starter news cannot be uniquely matched to the current NHL roster: {report['name']}")
            continue
        player=matches[0];item['playerId']=player['id'];item['name']=player['name']
        injuries=((context.get('sides')or{}).get(side)or{}).get('injuries')or[]
        if any(norm(p.get('name'))==norm(player['name']) and str(p.get('status','')).casefold()in ('out','injured reserve','inactive','suspended','suspension')for p in injuries):
            item['resolution']='conflicts with unavailable injury status'
            if report['status']=='Confirmed':context.setdefault('problems',[]).append(f"{game[side]} confirmed starter news conflicts with unavailable injury status: {player['name']}")
            continue
        current=(game.get('goalies')or{}).get(side)or{}
        same=norm(current.get('name'))==norm(player['name'])
        current_confirmed=str(current.get('status','')).casefold()=='confirmed'
        if current_confirmed and not same and report['status']=='Confirmed':
            # Neither feed supplies enough evidence here to decide which report
            # is newer. Preserve the point identity but test all roster goalies.
            game['goalies'][side]={**current,'status':'Expected'}
            item['resolution']='conflicting confirmations'
            context.setdefault('problems',[]).append(f"{game[side]} conflicting confirmed goalies: ESPN {current.get('name')} vs RotoWire {player['name']}")
        elif report['status']=='Confirmed' or not current.get('name'):
            old=current.get('name')
            game.setdefault('goalies',{})[side]={'name':player['name'],'status':report['status'],'source':'RotoWire','sourceUrl':url,'checkedAt':checked}
            item['resolution']='confirmed' if same else 'starter replaced' if old else 'starter supplied'
            if old and not same:item['previousName']=old
        else:
            item['resolution']='agrees' if same else 'expected reports differ'

def refresh(slates,get,now=None):
    now=now or dt.datetime.now(dt.timezone.utc);checked=now.isoformat();today=now.astimezone(ZoneInfo('America/New_York')).date().isoformat()
    work=[s for s in slates if s.get('date','')>=today and any(g.get('state')in ('FUT','PRE',None) for g in s['games'])]
    def fetch(s):
        url=URL+'?date='+s['date']+'&refresh='+str(int(now.timestamp()))
        try:return s,url,parse(get(url)),None
        except (ValueError,TypeError,OSError)as exc:return s,url,{},str(exc)
    with ThreadPoolExecutor(max_workers=3)as pool:
        for slate,url,reports,error in pool.map(fetch,work):
            for game in slate['games']:
                try:start=dt.datetime.fromisoformat(game['startUTC'].replace('Z','+00:00'))
                except (ValueError,TypeError,KeyError):continue
                if game.get('state')not in ('FUT','PRE',None) or start.tzinfo is None or now>=start:continue
                key=(game['away'],game['home'])
                if error or key not in reports:
                    game.setdefault('availability',{})['goalieNews']={'checkedAt':checked,'source':'RotoWire starting goalies','url':url,'status':'unavailable' if error else 'no matching game'}
                    continue
                reconcile(game,reports[key],url,checked)
