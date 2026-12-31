"""Matched fixed-camera screenshots: real arrival/exit plus rack inventory."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json, os
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('C:/Users/Administrator/AppData/Local/hermes/cache/scratch/flip-racks-qa');OUT.mkdir(exist_ok=True)
URL=os.environ.get('FLIP_TEST_URL',(ROOT/'index.html').as_uri())
results=[]
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 errors=[]
 for width,height in [(1440,900),(390,844),(390,667)]:
  page=b.new_page(viewport={'width':width,'height':height},device_scale_factor=1)
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(URL);page.evaluate('soundOn=false;Math.random=()=>.02')
  page.get_by_role('button',name='Open Shop',exact=True).click()
  page.wait_for_timeout(1500)
  assert page.evaluate('s.timeLeft===100&&!s.clockStarted&&s.visitors.length>0')
  page.wait_for_function('s.cust!==null',timeout=12000)
  page.evaluate('stopTimer();s.nextArrival=999;s.endless=true;s.upg.shelf=true;const seed=s.cust.item;s.stash=[1,4,12,7,15,19].map((n,i)=>({...seed,id:"display"+i,name:ITEMS[n][1],icon:ITEMS[n][0],cat:ITEMS[n][2],rarity:ITEMS[n][4],acquisitionDay:i%2?s.day:0,paid:20,sellPrice:55}));render()')
  page.wait_for_timeout(150)
  page.screenshot(path=str(OUT/f'{width}x{height}-front.png'))
  assert page.evaluate('JSON.parse($("shopCanvas").dataset.rackItems).length===6')
  assert page.evaluate('!s.visitors[0].moving&&Math.abs(s.visitors[0].heading)<.01')
  # Observe a real turn through side to back, not a teleported exit pose.
  page.evaluate('sellerPass();spawnNextCustomer()')
  page.wait_for_function('s.visitors[0].heading>1.1&&s.visitors[0].heading<2',timeout=2000)
  page.screenshot(path=str(OUT/f'{width}x{height}-side.png'))
  page.wait_for_function('s.visitors[0].moving&&s.visitors[0].heading>3',timeout=2000)
  page.screenshot(path=str(OUT/f'{width}x{height}-back.png'))
  assert page.evaluate('JSON.parse($("shopCanvas").dataset.actors)[0].facing==="back"')
  # A fixed, reduced-motion idle mesh must produce exactly identical pixels.
  page.emulate_media(reduced_motion='reduce')
  page.evaluate('s.visitors[0].state="counter";s.visitors[0].heading=0;stepVisitors(.01)')
  page.wait_for_timeout(100)
  one=page.locator('#shopCanvas').screenshot();page.wait_for_timeout(180)
  assert one==page.locator('#shopCanvas').screenshot(), 'Stationary body is not marching'
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  results.append({'viewport':[width,height],'rackItems':page.evaluate('JSON.parse($("shopCanvas").dataset.rackItems)'),'errors':errors.copy()})
  page.close()
 assert not errors,errors
 b.close()
(OUT/'results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
images=sorted(OUT.glob('*.png'))
(OUT/'gallery.html').write_text('<!doctype html><title>Flip Stash rack / turn QA</title><style>body{background:#182c25;color:white;font:16px sans-serif}img{max-width:95vw;max-height:80vh}figure{display:inline-block;margin:16px}</style>'+''.join(f'<figure><figcaption>{x.name}</figcaption><img src="{x.name}"></figure>' for x in images),encoding='utf-8')
print(json.dumps({'visual_smoke':'passed','viewports':len(results),'screenshots':len(images),'errors':errors,'gallery':str(OUT/'gallery.html')}))
