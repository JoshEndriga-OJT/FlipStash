"""Daily clock starts at first conversation, not at the doorway."""
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 page=b.new_page()
 page.goto((ROOT/'index.html').as_uri())
 page.evaluate('soundOn=false;startRun();s.nextArrival=999')
 page.wait_for_timeout(1200)
 assert page.evaluate('s.timeLeft===100&&!s.clockStarted'), 'Initial waiting must keep the full clock'
 page.evaluate('s.nextArrival=0;stepVisitors(.01)')
 assert page.evaluate('s.visitors.length===1&&!s.cust&&!s.clockStarted')
 page.evaluate('saveRun()');page.reload();page.evaluate('resumeRun()')
 assert page.evaluate('s.timeLeft===100&&!s.clockStarted')
 page.wait_for_function('s.cust!==null',timeout=12000)
 assert page.evaluate('s.clockStarted&&s.visitors[0].state==="counter"')
 page.evaluate('stopTimer();s.timeLeft=77;s.cust.done=true;spawnNextCustomer();s.nextArrival=999;startTimer()')
 page.wait_for_timeout(1200)
 assert page.evaluate('s.timeLeft===76&&s.clockStarted&&!s.cust'), 'Later waiting still costs time'
 page.evaluate('saveRun()');page.reload();page.evaluate('resumeRun();stopTimer()')
 assert page.evaluate('s.timeLeft===76&&s.clockStarted')
 page.evaluate('newDay();stopTimer();saveRun()')
 assert page.evaluate('s.timeLeft===100&&!s.clockStarted')
 for spent in [False,True]:
  page.evaluate('(spent)=>{s.timeLeft=spent?72:100;delete s.clockStarted;saveRun()}',spent)
  page.reload();page.evaluate('resumeRun();stopTimer()')
  assert page.evaluate('s.clockStarted') is spent, 'Legacy spent time must not pause again'
 page.evaluate('s.cust=makeSellerCustomer();s.timeLeft=100;delete s.clockStarted;saveRun()')
 page.reload();page.evaluate('resumeRun();stopTimer()')
 assert page.evaluate('s.clockStarted'), 'Legacy conversation starts clock'
 page.evaluate('setupTitle(false);startRun();stopTimer()')
 assert page.evaluate('!s.clockStarted&&s.timeLeft===100')
 b.close()
 print('PASS first-conversation clock, later waiting, persistence, migration, day/reset')
