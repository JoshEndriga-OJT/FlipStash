from playwright.sync_api import sync_playwright
from pathlib import Path
import json
out=Path('C:/Users/Administrator/AppData/Local/hermes/cache/scratch')
url=(Path(__file__).resolve().parents[1]/'index.html').as_uri()
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport={'width':1440,'height':900})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
 page.goto(url)
 page.get_by_role('button',name='Open Shop',exact=True).click()
 page.wait_for_function('s.cust!==null',timeout=12000)
 page.evaluate("stopTimer();soundOn=false;s.goal=9999;s.cash=1000;s.cust.ask=100;s.cust.item.rarity='Common';s.cust.item.major={txt:'Test hidden major',pen:.3};s.cust.item.small={txt:'Test hidden small',pen:.1};s.cust.item.knownMajor=false;s.cust.item.knownSmall=false;s.cust.item.checkedClean=false;render()")
 page.get_by_role('button',name='Make offer',exact=True).click()
 # Draft and validation through visible form.
 for value in ['', '0','-2','1.5','100001','1001']:
  page.locator('#haggleOffer').fill(value)
  page.get_by_role('button',name='Send offer').click()
  assert page.evaluate('!!s.cust.offerError')
 for value in ['Infinity','NaN']:
  page.evaluate('(v)=>{s.cust.offerDraft=v;submitOffer()}',value)
  assert page.evaluate('!!s.cust.offerError')
 page.locator('#haggleOffer').fill('70')
 page.evaluate('render()')
 assert page.locator('#haggleOffer').input_value()=='70'
 page.get_by_role('button',name='Send offer').click()
 page.wait_for_timeout(1150)
 assert page.evaluate('s.cust.ask===92&&!s.cust.done')
 page.locator('#haggleOffer').fill('84')
 page.get_by_role('button',name='Send offer').click()
 page.wait_for_timeout(1150)
 assert page.evaluate('s.cust.ask===84')
 # paper privacy, keyboard close and focus return
 page.locator('#itemPaper').click()
 assert 'Test hidden' not in page.locator('#paperBody').inner_text()
 page.keyboard.press('Escape')
 assert not page.locator('#paperModal').evaluate('(x)=>x.open')
 assert page.evaluate("document.activeElement.id==='itemPaper'")
 # inspection countdown and motion
 page.get_by_role('button',name='Check item manually',exact=False).click()
 page.wait_for_timeout(450)
 angle=page.locator('#shopCanvas').get_attribute('data-item-angle')
 page.evaluate("window.testCanvas=document.getElementById('shopCanvas');window.testPanel=document.querySelector('#stage .card')")
 page.wait_for_timeout(500)
 assert page.locator('#shopCanvas').get_attribute('data-item-angle')!=angle
 assert page.evaluate("testCanvas===document.getElementById('shopCanvas')&&testPanel===document.querySelector('#stage .card')")
 assert page.locator('#shopCanvas').get_attribute('data-inspecting')=='true'
 page.wait_for_timeout(2300)
 assert page.evaluate('s.cust.item.knownMajor&&!s.cust.item.knownSmall')
 assert page.locator('#shopCanvas').get_attribute('data-inspecting')=='false'
 page.locator('#itemPaper').click()
 assert 'Test hidden major' in page.locator('#paperBody').inner_text()
 assert 'Test hidden small' not in page.locator('#paperBody').inner_text()
 page.get_by_role('button',name='Return to counter').click()
 page.locator('#itemPaper').click()
 page.mouse.click(5,5)
 assert not page.locator('#paperModal').evaluate('(x)=>x.open')
 # purchase exact negotiated amount, buyer outcomes
 page.evaluate('sellerBuy()')
 assert page.evaluate('s.cash===916&&s.stash[0].paid===84')
 page.evaluate("s.day++;s.cust={type:'buyer',person:CUSTOMERS[1],item:s.stash[0],itemId:s.stash[0].id,offer:70,budget:100,mode:'haggle',chat:[],done:false};render()")
 page.get_by_role('button',name='Counteroffer',exact=True).click();page.locator('#haggleOffer').fill('120');page.get_by_role('button',name='Send offer').click();page.wait_for_timeout(1150)
 assert page.evaluate('s.cust.offer===100&&!s.cust.done')
 page.locator('#haggleOffer').fill('95');page.get_by_role('button',name='Send offer').click();page.wait_for_timeout(1150)
 page.evaluate("buyerDecision('accept')")
 assert page.evaluate('s.cash===1011&&s.stash.length===0')
 # seller refusal
 page.evaluate("s.cust=makeSellerCustomer();s.cust.ask=100;s.cust.offerDraft='1';s.cust.offerOpen=true;render()")
 page.get_by_role('button',name='Send offer').click();page.wait_for_timeout(1150)
 assert page.evaluate('s.cust.done')
 # all 20 models generate finite faces, and render each actual scene route
 models=page.evaluate("ITEMS.map(it=>{let count=0;const ok=itemModel(it[1],(ps,c)=>{if(ps.some(p=>p.some(n=>!Number.isFinite(n))))throw Error('bad vertex');count++});return {name:it[1],ok,count}})")
 assert len(models)==20 and all(m['ok'] and m['count']>5 for m in models)
 for m in models:
  page.evaluate("name=>{s.cust=makeSellerCustomer();s.cust.item.name=name;render()}",m['name']);page.wait_for_timeout(70)
  assert page.locator('#shopCanvas').get_attribute('data-item-model')==m['name']
 page.evaluate("s.cust.item.name='Film camera';render()")
 page.wait_for_timeout(1500)
 page.screenshot(path=str(out/'flip-desktop.png'))
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 # saved draft / queue
 page.get_by_role('button',name='Make offer',exact=True).click();page.locator('#haggleOffer').fill('37');queue=page.evaluate('s.shopQueue.map(p=>p.name)')
 page.reload();page.get_by_role('button',name='Resume Day',exact=False).click()
 assert page.locator('#haggleOffer').input_value()=='37'
 assert page.evaluate('s.shopQueue.map(p=>p.name)')==queue
 page.evaluate('stopTimer()')
 page.set_viewport_size({'width':390,'height':844})
 page.wait_for_timeout(800)
 page.screenshot(path=str(out/'flip-mobile.png'))
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 page.locator('#itemPaper').click();page.keyboard.press('Escape')
 page.locator('#haggleOffer').fill('25')
 page.evaluate('render()');assert page.locator('#haggleOffer').input_value()=='25'
 # Additional buyer validation / refusal; no direct cash mutation from negotiating.
 page.evaluate("clearActionTimer();s.cust=makeSellerCustomer();s.cust.item.paid=40;s.cust.item.sellPrice=100;s.cust.item.expertPrice=60;s.stash=[s.cust.item];s.cust={type:'buyer',person:CUSTOMERS[2],item:s.stash[0],itemId:s.stash[0].id,offer:70,budget:100,mode:'haggle',chat:[],done:false};render()")
 page.get_by_role('button',name='Counteroffer',exact=True).click();page.locator('#haggleOffer').fill('59');page.get_by_role('button',name='Send offer').click()
 assert 'expert floor' in page.locator('#offerError').inner_text()
 page.locator('#haggleOffer').fill('200');page.get_by_role('button',name='Send offer').click();page.wait_for_timeout(1150)
 assert page.evaluate('s.cust.done&&s.stash.length===1')
 # Native modal Tab confinement and Enter activation.
 page.locator('#itemPaper').focus();page.keyboard.press('Enter')
 page.keyboard.press('Tab')
 assert page.evaluate("document.getElementById('paperModal').contains(document.activeElement)")
 page.keyboard.press('Escape')
 # Emulated mobile touch, using the same shipped artifact.
 mobile=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True)
 mp=mobile.new_page();mp.on('pageerror',lambda e:errors.append(str(e)));mp.goto(url)
 mp.get_by_role('button',name='Open Shop',exact=True).tap()
 mp.wait_for_function('s.cust!==null',timeout=12000)
 mp.locator('#itemPaper').tap();assert mp.locator('#paperModal').evaluate('(e)=>e.open')
 mp.get_by_role('button',name='Return to counter').tap()
 client=mobile.new_cdp_session(mp)
 before=mp.evaluate("typeof shopTargetYaw")
 client.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':190,'y':370}]})
 client.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':250,'y':370}]})
 client.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
 assert mp.evaluate("typeof shopTargetYaw")==before=='undefined'
 mp.emulate_media(reduced_motion='reduce')
 mp.evaluate('stopTimer();sellerAsk()');mp.wait_for_timeout(350)
 assert mp.locator('#shopCanvas').get_attribute('data-inspecting')=='true'
 assert mp.locator('#shopCanvas').get_attribute('data-item-angle')=='0.000'
 mp.wait_for_timeout(2900)
 assert mp.locator('#shopCanvas').get_attribute('data-inspecting')=='false'
 mobile.close()
 assert not errors, errors
 print(json.dumps({'models':models,'errors':errors,'desktop_mobile':'passed','offers_paper_inspection_save':'passed'},indent=2))
 b.close()