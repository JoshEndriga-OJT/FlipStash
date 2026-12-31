"""Uncluttered scene, centered visitor routes, and offer controls."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('C:/Users/Administrator/AppData/Local/hermes/cache/scratch')
source=(ROOT/'index.html').read_text(encoding='utf-8')
assert 'aria-label="Cancel offer"' not in source, 'Remove offer Cancel, not other dialogs'
world=source.split('function initShopWorld(){')[1]
for geometry in ['[-4.6,4.6]', 'box(-2.45,', 'box(-2.5,']:
 assert geometry not in world, f'Removed furniture geometry remains: {geometry}'
assert 'side*9+unit*6+row*3+k' not in world
assert 'box(0,0,-.55,8.8,.86,1.65' in world, 'Keep working counter'
assert world.count('box(SHOP_DOOR.x,')==5, 'Frame, glass, both mullions and mat share door axis'
assert 'box(.6,' not in world, 'No offset doorway pieces remain'
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 errors=[]
 for width,height in [(1440,900),(390,844)]:
  page=b.new_page(viewport={'width':width,'height':height})
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto((ROOT/'index.html').as_uri())
  page.get_by_role('button',name='Open Shop',exact=True).click()
  page.evaluate('stopTimer();soundOn=false;s.nextArrival=0;stepVisitors(.001)')
  assert page.evaluate('s.visitors[0].x===0'), 'Arrival starts on counter/door axis'
  page.wait_for_function('s.cust!==null',timeout=12000)
  page.get_by_role('button',name='Make offer',exact=False).click()
  assert page.get_by_role('button',name='Cancel',exact=True).count()==0
  assert page.get_by_role('button',name='Send offer',exact=True).is_visible()
  page.locator('#haggleOffer').fill('0')
  page.get_by_role('button',name='Send offer',exact=True).click()
  assert page.locator('#haggleOffer').evaluate('(el)=>!el.validity.valid')
  page.evaluate('s.cash=10000')
  page.locator('#haggleOffer').fill(str(page.evaluate('s.cust.ask')))
  page.get_by_role('button',name='Send offer',exact=True).click()
  page.wait_for_function('s.cust.haggledCount===1&&!busyLabel')
  assert page.get_by_role('button',name="No thanks, I'll pass.",exact=False).is_visible()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.screenshot(path=str(OUT/f'flip-simplified-{width}x{height}.png'))
  page.evaluate("s.cust=null;s.activeVisitor=null;s.nextArrival=999;s.visitors=[{id:'exit',person:CUSTOMERS[0],kind:'browse',x:0,z:11,state:'leaving'}];stepVisitors(.4)")
  assert page.evaluate('s.visitors[0].x===0&&s.visitors[0].z>11'), 'Exit stays on door axis'
  page.evaluate('s.timeLeft=0;for(let i=0;i<100;i++)stepVisitors(.1)')
  assert page.evaluate("s.phase==='dayend'&&s.visitors.length===0")
  page.wait_for_timeout(100)
  assert page.locator('#shopCanvas').get_attribute('data-lighting')=='night'
  page.close()
 assert not errors,errors
 b.close()
 print('PASS simplified geometry, centered arrival/exit, offer validation/pass, night, two viewports, no JS errors/overflow')
