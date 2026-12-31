"""Menu developer tools, separated visitor targets, and compact counter item."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport={'width':1440,'height':900})
 page.goto((ROOT/'index.html').as_uri())
 page.get_by_role('button',name='Open Shop',exact=True).click()
 page.evaluate('stopTimer();soundOn=false;s.nextArrival=0;stepVisitors(.01)')
 page.wait_for_function('s.cust!==null',timeout=12000)
 page.get_by_role('button',name='Open menu').click()
 assert page.locator('#menuPanel').is_visible()
 page.get_by_role('button',name='Developer Options').click()
 assert page.locator('#devTools').is_visible()
 page.locator('#devCash').fill('250')
 page.get_by_role('button',name='Give cash').click()
 assert page.evaluate('s.cash===350')
 page.locator('#devUpgrade').select_option('research')
 page.get_by_role('button',name='Unlock').click()
 assert page.evaluate('s.upg.research===true')
 page.locator('#devItem').select_option('14')
 page.get_by_role('button',name='Acquire').click()
 assert page.evaluate('s.stash.some(it=>it.name===ITEMS[14][1])')
 assert float(page.locator('#shopCanvas').get_attribute('data-counter-item-scale')) < 1
 page.evaluate("s.visitors=[{id:'active',person:CUSTOMERS[0],kind:'seller',x:0,z:2,state:'counter',heading:0},{id:'q1',person:CUSTOMERS[1],kind:'seller',x:0,z:12.3,state:'entering',heading:0},{id:'q2',person:CUSTOMERS[2],kind:'seller',x:0,z:12.3,state:'entering',heading:0}];s.activeVisitor='active';stepVisitors(.01)")
 assert page.evaluate('Math.hypot(s.visitors[1].x-s.visitors[2].x,s.visitors[1].z-s.visitors[2].z)>=.77')
 page.get_by_role('button',name='Back to Main Menu').click()
 assert page.evaluate('s.phase==="title"')
 b.close()
print('PASS menu, developer tools, compact counter item, visitor spacing')
