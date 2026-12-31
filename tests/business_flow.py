"""Scheduled visitors and inventory lifecycle in real Chromium."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport={'width':1440,'height':900})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((ROOT/'index.html').as_uri())
 page.get_by_role('button',name='Open Shop',exact=True).click()
 assert page.evaluate('s.cust===null'), 'Day must open empty, not with an instant customer'
 page.evaluate('stopTimer();soundOn=false')
 page.wait_for_function('s.cust!==null',timeout=12000)
 assert page.evaluate('s.visitors.length<=3 && s.visitors.find(v=>v.id===s.activeVisitor).z===2')
 assert page.locator('#haggleOffer').count()==0, 'Offer amount is opt-in'
 page.get_by_role('button',name='Make offer',exact=True).click()
 page.locator('#haggleOffer').fill('0')
 page.get_by_role('button',name='Send offer',exact=True).click()
 assert page.evaluate('!!s.cust.offerError')
 page.evaluate('s.cash=1000;sellerBuy()')
 assert page.evaluate('s.stash[0].acquisitionDay===s.day && makeBuyerCustomer()===null'), 'New stock is quarantined'
 page.evaluate('s.timeLeft=0;for(let i=0;i<100;i++)stepVisitors(.1)')
 assert page.locator('#workbench').is_visible()
 page.evaluate('s.day++;newDay();stopTimer()')
 assert page.evaluate('eligibleStock().length===1')
 page.wait_for_function('s.cust!==null',timeout=12000)
 page.evaluate('s.upg.tool=true;s.cust.item.checkedClean=false;s.cust.item.knownMajor=false;s.cust.item.knownSmall=false;render();sellerAsk()')
 assert page.evaluate('!!busyLabel && !s.cust.item.knownMajor'), 'Research must finish before results'
 page.wait_for_timeout(600)
 assert page.locator('#researchDesk').is_visible()
 page.wait_for_timeout(2600)
 assert page.evaluate('s.cust.item.knownMajor && !busyLabel')
 assert not errors,errors
 b.close()
 print('PASS scheduled doorway arrival')
