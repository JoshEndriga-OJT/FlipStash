"""Open racks display only owned models, with capacity and overnight status."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page()
 page.goto((ROOT/'index.html').as_uri());page.evaluate('soundOn=false;startRun();stopTimer()')
 page.wait_for_timeout(150)
 assert page.locator('#shopCanvas').get_attribute('data-rack-slots')=='4', 'Four real display slots at base capacity'
 assert page.evaluate('JSON.parse($("shopCanvas").dataset.rackItems).length===0'), 'No filler merchandise'
 page.evaluate('s.cust=makeSellerCustomer();s.cash=999;sellerBuy();stopTimer()')
 page.wait_for_timeout(100)
 assert page.evaluate('JSON.parse($("shopCanvas").dataset.rackItems)[0].id===s.stash[0].id')
 assert page.evaluate('JSON.parse($("shopCanvas").dataset.rackItems)[0].pending&&!eligibleStock().length')
 page.evaluate('s.day++;s.endless=true;s.upg.shelf=true;const seed=s.stash[0];s.stash=ITEMS.slice(0,6).map((v,i)=>({...seed,id:"stock"+i,name:v[1]}));render()')
 page.wait_for_timeout(100)
 assert page.locator('#shopCanvas').get_attribute('data-rack-slots')=='6'
 assert page.evaluate('JSON.parse($("shopCanvas").dataset.rackItems).every((r,i)=>r.id===s.stash[i].id&&r.name===s.stash[i].name&&!r.pending)')
 assert page.evaluate('rackLayout().length===6&&rackLayout().every(r=>Math.abs(r.x)<5&&r.z>4&&r.z<12)')
 page.evaluate('s.cust=makeBuyerCustomer();buyerDecision("accept");render()')
 page.wait_for_timeout(100)
 assert page.evaluate('JSON.parse($("shopCanvas").dataset.rackItems).length===5')
 page.evaluate('saveRun()');page.reload();page.evaluate('resumeRun();stopTimer()');page.wait_for_timeout(100)
 assert page.evaluate('JSON.parse($("shopCanvas").dataset.rackItems).length===5')
 b.close();print('PASS actual rack inventory, purchase/sale/save, pending stock and upgraded capacity')
