"""Visitor headings rotate the whole mesh and idle poses do not walk."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True);page=b.new_page()
 page.goto((ROOT/'index.html').as_uri());page.evaluate('soundOn=false;startRun();stopTimer();window.manualStep=stepVisitors;stepVisitors=()=>{};s.nextArrival=999;s.visitors=[{id:"a",person:CUSTOMERS[0],kind:"seller",x:0,z:2,state:"leaving",heading:0}];manualStep(.1)')
 assert page.evaluate('s.visitors[0].heading>0&&s.visitors[0].heading<=.361'), 'Turning is bounded'
 assert page.evaluate('!s.visitors[0].moving&&s.visitors[0].z===2'), 'Turn before walking away'
 page.evaluate('for(let i=0;i<12;i++)manualStep(.1)')
 assert page.evaluate('Math.abs(s.visitors[0].heading-Math.PI)<.01&&s.visitors[0].z>2')
 page.wait_for_timeout(100)
 assert page.evaluate('JSON.parse($("shopCanvas").dataset.actors)[0].facing==="back"')
 page.evaluate('s.visitors[0].state="counter";s.visitors[0].heading=0;manualStep(.1)')
 assert page.evaluate('!s.visitors[0].moving')
 page.wait_for_timeout(100)
 assert page.evaluate('JSON.parse($("shopCanvas").dataset.actors)[0].facing==="front"')
 page.evaluate('s.visitors[0].kind="browse";s.visitors[0].state="browsing";s.visitors[0].x=-3.2;s.visitors[0].z=6;s.visitors[0].dwell=99;for(let i=0;i<15;i++)manualStep(.1)')
 assert page.evaluate('Math.abs(s.visitors[0].heading)>2.9&&!s.visitors[0].moving')
 page.emulate_media(reduced_motion='reduce')
 page.evaluate('s.visitors[0].heading=0;s.visitors[0].state="leaving";manualStep(.1)')
 assert page.evaluate('s.visitors[0].heading>2'), 'Reduced motion resolves heading without turning animation'
 page.evaluate('saveRun()');page.reload();page.evaluate('resumeRun();stopTimer()')
 assert page.evaluate('Number.isFinite(s.visitors[0].heading)')
 b.close();print('PASS bounded full-body heading, front/back, rack-facing, stationary and reduced-motion/save')
