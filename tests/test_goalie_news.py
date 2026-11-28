import copy,datetime as dt,sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import goalie_news as N
import v4_update as U
import v4_model as M
import availability as A

NOW=dt.datetime(2026,11,28,15,tzinfo=dt.timezone.utc)
def game():
 return dict(away='MTL',home='VGK',state='FUT',startUTC='2026-11-28T21:00:00Z',
  goalies={'away':{'name':'First Goalie','status':'Expected'}},
  availability={'sides':{'away':{'roster':[{'id':1,'position':'G','name':'First Goalie'},{'id':2,'position':'G','name':'Second Goalie'}]}}})
def row(name='Second Goalie',status='Confirmed'):
 return {'visitteam':'MON','hometeam':'LAS','visitPlayer':name,'visitStatus':status,'homePlayer':'','homeStatus':'Unknown'}

def test_confirmed_replacement_enters_fitted_rates_before_freeze():
 g=game();N.refresh([{'date':'2026-11-28','games':[g]}],lambda _: [row()],now=NOW)
 assert g['goalies']['away']['name']=='Second Goalie' and g['goalies']['away']['status']=='Confirmed'
 assert g['availability']['goalieNews']['sides']['away']['previousName']=='First Goalie'
 state=M.State();state.GK={1:[5,10,100],2:[15,10,100]}
 names,ids=U.resolve_goalies(state,g)
 assert ids['away']==2
 old=state.features('2026-11-28','MTL','VGK',1,None)
 new=state.features('2026-11-28','MTL','VGK',2,None)
 assert new['a_gq']>old['a_gq']
 assert M.xrow(new,'h')[M.FEATS.index('ogq')]>M.xrow(old,'h')[M.FEATS.index('ogq')]

def test_conflicting_confirmations_never_arbitrarily_choose_or_skip_sensitivity():
 g=game();g['goalies']['away']['status']='Confirmed'
 N.reconcile(g,N.parse([row()])[('MTL','VGK')],'source','now')
 assert g['goalies']['away']=={'name':'First Goalie','status':'Expected'}
 A.finalize([{'games':[g]}]);assert 'conflicting confirmed' in g['availability']['blockReason']
 assert len(U.goalie_candidates(M.State(),g,'away'))==2

def test_unconfirmed_conflict_does_not_invent_a_confirmed_starter():
 g=game();N.reconcile(g,N.parse([row(status='Expected')])[('MTL','VGK')],'source','now')
 assert g['goalies']['away']=={'name':'First Goalie','status':'Expected'}
 assert not g['availability'].get('problems')
 assert g['availability']['goalieNews']['sides']['away']['resolution']=='expected reports differ'

def test_failed_optional_source_retains_espn_and_is_disclosed():
 for body in [None,{},'error']:
  g=game();N.refresh([{'date':'2026-11-28','games':[g]}],lambda _:body,now=NOW)
  assert g['goalies']['away']['name']=='First Goalie'
  assert g['availability']['goalieNews']['status']=='unavailable'
  assert not g['availability'].get('problems')

def test_wrong_matchup_no_missing_value_or_duplicate_can_confirm():
 with pytest.raises(ValueError):N.parse([row(),row()])
 with pytest.raises(ValueError):N.parse([row(status='Probably')])
 g=game();N.refresh([{'date':'2026-11-28','games':[g]}],lambda _:[{**row(),'hometeam':'BOS'}],now=NOW)
 assert g['availability']['goalieNews']['status']=='no matching game'
 assert g['goalies']['away']['status']=='Expected'

def test_same_name_confirmation_upgrades_status_but_expected_does_not():
 for status in ['Expected','Confirmed']:
  g=game();N.reconcile(g,N.parse([row('First Goalie',status)])[('MTL','VGK')],'source','now')
  assert g['goalies']['away']['status']==status
  assert 'previousName' not in g['availability']['goalieNews']['sides']['away']

def test_missing_espn_can_use_roster_matched_expected_report():
 g=game();g['goalies']['away']=None
 N.reconcile(g,N.parse([row(status='Expected')])[('MTL','VGK')],'source','now')
 assert g['goalies']['away']['name']=='Second Goalie' and g['goalies']['away']['status']=='Expected'

def test_unknown_identity_and_unavailable_injury_preserve_forecast_and_block_conflict():
 for unavailable in [False,True]:
  g=game()
  if unavailable:g['availability']['sides']['away']['injuries']=[{'name':'Second Goalie','status':'Out','position':'G'}]
  else:g['availability']['sides']['away']['roster']=[]
  N.reconcile(g,N.parse([row()])[('MTL','VGK')],'source','now');A.finalize([{'games':[g]}])
  assert g['availability']['blockReason']
  assert g['goalies']['away']['name']=='First Goalie'

def test_started_or_historical_games_never_get_future_news():
 g=game();g['state']='OFF';before=copy.deepcopy(g);calls=[]
 N.refresh([{'date':'2026-11-28','games':[g]}],lambda u:calls.append(u),now=NOW)
 assert g==before and not calls
 g=game();g['startUTC']='2026-11-28T14:00:00Z';before=copy.deepcopy(g)
 N.refresh([{'date':'2026-11-28','games':[g]}],lambda _:[row()],now=NOW)
 assert g==before
 g=game();N.refresh([{'date':'2026-11-27','games':[g]}],lambda u:calls.append(u),now=NOW)
 assert not calls

def test_repeated_requests_fetch_news_each_time():
 calls=[];g=game()
 def get(url):calls.append(url);return [row()]
 for _ in range(2):N.refresh([{'date':'2026-11-28','games':[g]}],get,now=NOW)
 assert len(calls)==2 and all('date=2026-11-28' in u for u in calls)
