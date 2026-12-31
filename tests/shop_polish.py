"""Empty opening, waiting saves, occupancy, research and responsive layouts."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('C:/Users/Administrator/AppData/Local/hermes/cache/scratch')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 errors=[];results=[]
 for width,height in [(1440,900),(390,844),(390,667)]:
  page=b.new_page(viewport={'width':width,'height':height})
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto((ROOT/'index.html').as_uri());page.wait_for_timeout(120)
  assert page.locator('.look-controls').count()==0
  assert page.locator('#shopCanvas').get_attribute('data-people-count')=='0'
  assert page.locator('#shopCanvas').get_attribute('data-lighting')=='night'
  page.evaluate("document.addEventListener('click',()=>{window.openSnapshot={empty:!s.cust&&s.visitors?.length===0}}, {once:true})")
  page.get_by_role('button',name='Open Shop',exact=True).click()
  assert page.evaluate('openSnapshot.empty')
  page.evaluate('stopTimer();soundOn=false;saveRun()')
  page.reload();page.get_by_role('button',name='Resume Day',exact=False).click();page.evaluate('stopTimer()')
  assert page.evaluate('s.cust===null')
  page.wait_for_function('s.visitors.length===1',timeout=5000)
  assert page.evaluate('!s.cust && s.visitors[0].z>2')
  page.evaluate('saveRun()');saved=page.evaluate('JSON.parse(localStorage.getItem(SAVE_KEY)).visitors[0]')
  page.reload();page.get_by_role('button',name='Resume Day',exact=False).click();page.evaluate('stopTimer()')
  assert page.evaluate('s.visitors[0].id')==saved['id']
  page.wait_for_function('s.cust!==null',timeout=12000)
  page.wait_for_timeout(250)
  assert page.evaluate('!s.visitors.find(v=>v.id===s.activeVisitor).moving')
  assert page.locator('#haggleOffer').count()==0
  assert page.locator('#chatBox').is_visible()
  page.screenshot(path=str(OUT/f'flip-business-{width}x{height}.png'))
  page.evaluate('s.upg.research=true;render();sellerAsk()')
  page.wait_for_timeout(1000)
  assert page.locator('#researchDesk').is_visible()
  desk=page.locator('#researchDesk').bounding_box();stage=page.locator('#stage').bounding_box()
  assert desk['y']+desk['height']<stage['y'] or desk['x']+desk['width']<stage['x']
  page.screenshot(path=str(OUT/f'flip-research-{width}x{height}.png'))
  page.wait_for_timeout(2200)
  assert page.evaluate('s.cust.item.researched')
  # Force a browse-only arrival through the scheduler (not a trade fixture).
  page.evaluate("s.nextArrival=s.shopElapsed;window.oldRandom=Math.random;Math.random=()=>.1;stepVisitors(.05);Math.random=oldRandom")
  assert page.evaluate("s.visitors.some(v=>v.kind==='browse')")
  assert page.evaluate("(()=>{for(let i=0;i<500;i++)stepVisitors(.1);return s.visitors.length<=3})()")
  page.evaluate('s.cash=500;sellerBuy();s.timeLeft=0;for(let i=0;i<100;i++)stepVisitors(.1)')
  assert page.evaluate('s.stash[0].acquisitionDay===s.day')
  page.evaluate("s.stash[0].cleanable=true;s.stash[0].cleanCost=15;s.stash[0].knownMajor=false;s.stash[0].knownSmall=false;s.stash[0].checkedClean=false;render();workbenchCheck(s.stash[0].id)")
  assert page.evaluate('!!busyLabel&&!s.stash[0].knownMajor')
  page.wait_for_timeout(3200)
  assert page.evaluate('s.stash[0].knownMajor&&s.stash[0].knownSmall')
  before=page.evaluate('[s.cash,s.stash[0].value,s.stash[0].paid]')
  page.evaluate('cleanItem(s.stash[0].id)')
  assert page.evaluate('s.cash')==before[0]-15
  assert page.evaluate('s.stash[0].value')>before[1]
  page.evaluate('advanceDay();stopTimer()')
  assert page.evaluate('s.cust===null && s.visitors.length===0 && eligibleStock().length===1')
  low=page.evaluate('s.stash[0].sellPrice=itemMarketValue(s.stash[0])*.65;trafficProfile()')
  high=page.evaluate('s.stash[0].sellPrice=itemMarketValue(s.stash[0])*2;trafficProfile()')
  assert low['interval']<high['interval'] and low['buyerChance']>high['buyerChance']
  assert page.evaluate('s.visitors.length<=3')
  # A browse-only visitor dwells, exits, and never owns the counter.
  page.evaluate("s.visitors=[{id:'browse-test',person:CUSTOMERS[4],kind:'browse',x:-3.2,z:6,state:'browsing',dwell:.2,moving:false}];s.cust=null;s.activeVisitor=null;s.nextArrival=9999;stepVisitors(.3)")
  assert page.evaluate("s.visitors[0].state==='leaving'&&!s.cust")
  page.evaluate('for(let i=0;i<80;i++)stepVisitors(.1)')
  assert page.evaluate('s.visitors.length===0&&!s.cust')
  # Existing saves without acquisition metadata remain eligible.
  page.evaluate('delete s.stash[0].acquisitionDay;saveRun()')
  page.reload();page.get_by_role('button',name='Resume Day',exact=False).click()
  assert page.evaluate('eligibleStock().length===1')
  remaining=page.evaluate('s.timeLeft');page.wait_for_timeout(1200)
  assert page.evaluate('s.timeLeft')==remaining, 'No conversation yet on the new day'
  page.evaluate('stopTimer();s.timeLeft=0;for(let i=0;i<100;i++)stepVisitors(.1)')
  assert page.evaluate("s.phase==='dayend'")
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  results.append({'viewport':[width,height],'lifecycle_saves_workbench_traffic':'passed'})
  page.close()
 assert not errors,errors
 b.close();print(json.dumps({'results':results,'errors':errors}))
