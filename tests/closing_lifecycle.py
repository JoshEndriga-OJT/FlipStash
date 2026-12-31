"""Closing drains real visitors before workbench, including saved departures."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('C:/Users/Administrator/AppData/Local/hermes/cache/scratch')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 errors=[]
 for width,height in [(1440,900),(390,844)]:
  page=b.new_page(viewport={'width':width,'height':height})
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto((ROOT/'index.html').as_uri())
  page.get_by_role('button',name='Open Shop',exact=True).click()
  page.evaluate('stopTimer();soundOn=false')
  page.wait_for_function('s.cust!==null',timeout=12000)
  page.evaluate("""s.nextArrival=0;s.visitors.push(
   {id:'queue',person:CUSTOMERS[3],kind:'seller',x:1.6,z:5,state:'entering'},
   {id:'browse',person:CUSTOMERS[4],kind:'browse',x:-3.2,z:6,state:'browsing',dwell:999});
   s.timeLeft=0;stepVisitors(.1)""")
  assert page.evaluate("s.visitors.filter(v=>v.state==='leaving').length===2"), 'Timeout must send queue and browsers out'
  assert page.evaluate("s.phase==='counter'&&s.cust&&!s.cust.done&&s.visitors.length===3")
  assert page.get_by_role('button',name='Close early',exact=False).count()==0
  page.evaluate('saveRun()')
  page.reload();page.get_by_role('button',name='Resume Day',exact=False).click();page.evaluate('stopTimer()')
  assert page.evaluate('s.closing&&s.cust&&!s.cust.done')
  page.evaluate('for(let i=0;i<80;i++)stepVisitors(.1)')
  assert page.evaluate("s.visitors.length===1&&s.phase==='counter'")
  page.screenshot(path=str(OUT/f'flip-closing-trade-{width}.png'))
  page.get_by_role('button',name="No thanks, I'll pass.",exact=False).click()
  page.wait_for_function('s.cust===null')
  assert page.evaluate("s.visitors.length===1&&s.visitors[0].state==='leaving'&&s.phase==='counter'")
  z=page.evaluate('s.visitors[0].z');page.wait_for_timeout(1200) # turn around, then walk
  assert page.evaluate('s.visitors[0].z')>z
  cash=page.evaluate('s.cash');page.evaluate("sellerBuy();buyerDecision('accept')")
  assert page.evaluate('s.cash')==cash
  page.screenshot(path=str(OUT/f'flip-closing-exit-{width}.png'))
  page.evaluate('saveRun()');saved=page.evaluate('s.visitors[0].z')
  page.reload();page.get_by_role('button',name='Resume Day',exact=False).click();page.evaluate('stopTimer()')
  assert page.evaluate("s.phase==='counter'&&!s.cust&&s.visitors[0].z")>=saved
  page.wait_for_function("s.phase==='dayend'",timeout=10000)
  assert page.evaluate('s.visitors.length===0')
  assert page.locator('#workbench').is_visible()
  page.evaluate("window.renders=0;window.oldRender=render;render=()=>{renders++;oldRender()};for(let i=0;i<20;i++){stepVisitors(.1);endDay()}")
  assert page.evaluate('renders')==0, 'Closing transition is idempotent'
  page.evaluate('advanceDay();stopTimer()')
  assert page.evaluate('!s.closing&&s.timeLeft===DAY_SECONDS&&s.visitors.length===0')
  page.evaluate('endDay()')
  assert page.evaluate("s.phase==='counter'"), 'No early closing path'
  page.evaluate("s.visitors=[{id:'alone',person:CUSTOMERS[0],kind:'browse',x:-3,z:6,state:'browsing',dwell:99}];s.timeLeft=0;stepVisitors(.1)")
  assert page.evaluate("s.phase==='counter'&&s.visitors[0].state==='leaving'")
  page.evaluate('for(let i=0;i<80;i++)stepVisitors(.1)')
  assert page.evaluate("s.phase==='dayend'")
  page.evaluate('advanceDay();stopTimer();s.timeLeft=0;stepVisitors(.1)')
  assert page.evaluate("s.phase==='dayend'&&s.visitors.length===0")
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  # A goal-reaching final sale must drain before showing the win summary too.
  page.evaluate("advanceDay();stopTimer();s.cust=makeSellerCustomer();let it=s.cust.item;it.acquisitionDay=0;it.paid=5;it.sellPrice=50;s.stash=[it];s.goal=s.cash+1;s.cust={type:'buyer',person:CUSTOMERS[0],item:it,itemId:it.id,mode:'instant',chat:[],done:false};s.activeVisitor='winner';s.visitors=[{id:'winner',person:CUSTOMERS[0],kind:'buyer',x:0,z:2,state:'counter'}];s.timeLeft=0;buyerDecision('accept');stepVisitors(.1)")
  assert page.evaluate("s.phase==='counter'&&s.visitors[0].state==='leaving'"), 'Win must not teleport last customer'
  page.evaluate('for(let i=0;i<80;i++)stepVisitors(.1)')
  assert page.evaluate("s.phase==='win'&&s.visitors.length===0")
  page.close()
 assert not errors,errors
 b.close()
 print(json.dumps({'closing_lifecycle':'passed','viewports':2,'errors':errors}))
