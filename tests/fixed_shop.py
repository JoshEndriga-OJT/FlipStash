"""Fixed camera, no signage/drawers, reachable inline stock and item paper."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('C:/Users/Administrator/AppData/Local/hermes/cache/scratch')
source=(ROOT/'index.html').read_text(encoding='utf-8')
assert 'shopTargetYaw' not in source, 'Camera must have no look controller'
assert not any(x in source for x in ['PRE-LOVED FINDS','COLLECTIBLES','BUY · SELL · TRADE','OPEN / FLIP STASH','toggleDrawer','data-drawer'])
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 errors=[]
 for width,height in [(1440,900),(390,844),(390,667)]:
  page=b.new_page(viewport={'width':width,'height':height})
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto((ROOT/'index.html').as_uri())
  page.get_by_role('button',name='Open Shop',exact=True).click()
  page.evaluate('stopTimer();soundOn=false')
  page.wait_for_function('s.cust!==null',timeout=12000)
  page.evaluate('s.cash=1000;sellerBuy();render()')
  assert page.locator('#stage #stashBox').is_visible()
  before=page.evaluate('s.stash[0].sellPrice')
  page.locator('#stashBox').get_by_role('button',name='+',exact=True).click()
  assert page.evaluate('s.stash[0].sellPrice')==before+10
  page.locator('#itemPaper').click();assert page.locator('#paperModal').evaluate('(e)=>e.open')
  page.get_by_role('button',name='Return to counter').click()
  page.mouse.move(100,200);page.mouse.down();page.mouse.move(300,350);page.mouse.up()
  assert page.evaluate("typeof shopTargetYaw==='undefined'")
  page.screenshot(path=str(OUT/f'flip-fixed-stock-{width}x{height}.png'))
  page.evaluate('s.timeLeft=0;for(let i=0;i<100;i++)stepVisitors(.1)')
  assert page.locator('#stage #stashBox').is_visible()
  page.locator('#stashBox').get_by_role('button',name='-',exact=True).click()
  assert page.evaluate('s.stash[0].sellPrice')==before
  assert page.locator('#workbench').is_visible()
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  page.close()
 assert not errors,errors
 b.close()
 print('PASS fixed camera, inline stock pricing, paper, workbench: three viewports; no JS errors')
