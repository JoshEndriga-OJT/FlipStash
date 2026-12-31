"""Real Edge regression for held-item framing and solid meshes."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json
ROOT=Path(__file__).resolve().parents[1]
OUT=Path('C:/Users/Administrator/AppData/Local/hermes/cache/scratch')
with sync_playwright() as p:
 b=p.chromium.launch(channel='msedge',headless=True)
 page=b.new_page(viewport={'width':1440,'height':900})
 errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((ROOT/'index.html').as_uri())
 page.get_by_role('button',name='Open Shop',exact=True).click()
 page.wait_for_function('s.cust!==null',timeout=12000)
 page.evaluate("stopTimer();soundOn=false;s.cust.item.name='Limited plush';render()")
 dimensions=page.evaluate("(()=>{let v=[];itemModel('Limited plush',ps=>v.push(...ps));return [0,1,2].map(i=>Math.max(...v.map(p=>p[i]))-Math.min(...v.map(p=>p[i])))})()")
 assert dimensions[2]>.4, 'Plush needs substantial rounded front-to-back depth'
 assert page.evaluate("(()=>{let fs=[];itemModel('Retro pager',ps=>fs.push(ps));return fs.some(ps=>ps.every(p=>p[1]===0))})()"), 'Box models must have closed undersides when lifted'
 jacket=page.evaluate("(()=>{let v=[];itemModel('Vintage denim jacket',ps=>v.push(...ps));return Math.max(...v.map(p=>p[2]))-Math.min(...v.map(p=>p[2]))})()")
 assert jacket>=.2, 'Jacket torso and sleeves need wearable volume'
 page.get_by_role('button',name='Check item manually',exact=False).click()
 page.wait_for_timeout(1100)
 assert page.locator('#shopCanvas').get_attribute('data-inspection-style')=='closeup', 'Manual check must show an item-only close-up'
 assert abs(float(page.locator('#shopCanvas').get_attribute('data-item-angle')))<1.3, 'No full spin'
 assert 'ROTATING' not in page.locator('#inspectionCue').inner_text()
 page.screenshot(path=str(OUT/'flip-held-desktop.png'))
 page.wait_for_timeout(2150)
 assert page.locator('#shopCanvas').get_attribute('data-inspecting')=='false'
 assert page.evaluate('!!s.cust.item.inspectionResult')
 # All models at front/side hold poses, in the actual renderer, both viewport sizes.
 names=page.evaluate('ITEMS.map(i=>i[1])')
 records=[]
 for width,height in [(1440,900),(390,844),(390,667)]:
  page.set_viewport_size({'width':width,'height':height})
  for name in names:
   for progress in [.22,.4,.7]:
    page.evaluate("([name,progress])=>{s.cust.item.name=name;busyLabel='Checking item';actionEndsAt=Date.now()+3000*(1-progress)}",[name,progress])
    page.wait_for_timeout(80)
    bounds=json.loads(page.locator('#shopCanvas').get_attribute('data-item-bounds'))
    stage=page.locator('#stage').bounding_box()
    assert bounds['left']>=0 and bounds['right']<=width and bounds['top']>=185 and bounds['bottom']<=height, (name,width,bounds)
    if width<700: assert bounds['bottom']<stage['y'], (name,width,bounds,stage)
    assert max(bounds['right']-bounds['left'],bounds['bottom']-bounds['top'])>90, (name,width,height,progress,bounds,stage)
    records.append({'name':name,'width':width,'progress':progress,'bounds':bounds})
   if name=='Limited plush':
    page.screenshot(path=str(OUT/f'flip-held-{width}x{height}.png'))
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 # The close-up builder may only receive geometry from itemModel, not hand meshes.
 source=(ROOT/'index.html').read_text(encoding='utf-8')
 closeup=source.split('const mesh=[];itemModel(s.cust.item.name,',1)[1].split('const lift=',1)[0]
 assert 'roundedMesh(' not in closeup and 'item:false' not in closeup
 # Real mobile action: sample every phase through the unmodified three-second timer.
 page.set_viewport_size({'width':390,'height':844})
 page.evaluate("clearActionTimer();busyLabel='';s.cust=makeSellerCustomer();s.cust.item.name='Limited plush';render()")
 page.get_by_role('button',name='Check item manually',exact=False).click()
 phases=set()
 for tick in range(32):
  page.wait_for_timeout(85)
  phases.add(page.locator('#shopCanvas').get_attribute('data-inspection-phase'))
  if tick==10: page.screenshot(path=str(OUT/'flip-held-mobile-live.png'))
 assert {'lift','front','sides','finish','set-down'}<=phases, phases
 page.wait_for_timeout(300)
 assert page.locator('#shopCanvas').get_attribute('data-inspecting')=='false'
 # Reduced motion holds a steady front view while the real countdown completes.
 page.emulate_media(reduced_motion='reduce')
 page.evaluate("clearActionTimer();busyLabel='';s.cust=makeSellerCustomer();s.cust.item.name='Limited plush';render();sellerAsk()")
 page.wait_for_timeout(500)
 first=page.locator('#shopCanvas').get_attribute('data-item-bounds')
 page.wait_for_timeout(500)
 assert first==page.locator('#shopCanvas').get_attribute('data-item-bounds')
 assert page.locator('#shopCanvas').get_attribute('data-item-angle')=='0.000'
 page.wait_for_timeout(2200)
 assert page.locator('#shopCanvas').get_attribute('data-inspecting')=='false'
 # Contact sheet uses the shipped meshes, front and exact 90-degree side, no substitutes.
 page.set_viewport_size({'width':1200,'height':1600})
 page.evaluate("""()=>{
 const c=document.createElement('canvas');c.id='audit';c.width=1200;c.height=1600;c.style='position:fixed;inset:0;z-index:1000;background:#e6ddc4';document.body.append(c);const ctx=c.getContext('2d');ctx.fillStyle='#e6ddc4';ctx.fillRect(0,0,1200,1600);
 ITEMS.forEach((item,index)=>{const col=index%4,row=Math.floor(index/4),x=col*300,y=row*320;ctx.fillStyle='#263c40';ctx.font='16px sans-serif';ctx.fillText(item[1],x+10,y+25);
 [0,Math.PI/2].forEach((angle,k)=>{let fs=[];itemModel(item[1],(ps,color)=>fs.push({color,ps:ps.map(p=>{let xx=p[0]*Math.cos(angle)-p[2]*Math.sin(angle),zz=p[0]*Math.sin(angle)+p[2]*Math.cos(angle);return [xx,p[1]*.94-zz*.34,p[1]*.34+zz*.94]})}));let vs=fs.flatMap(f=>f.ps),min=[0,1].map(i=>Math.min(...vs.map(p=>p[i]))),max=[0,1].map(i=>Math.max(...vs.map(p=>p[i]))),scale=Math.min(125/(max[0]-min[0]),225/(max[1]-min[1]));fs.sort((a,b)=>b.ps.reduce((v,p)=>v+p[2],0)/b.ps.length-a.ps.reduce((v,p)=>v+p[2],0)/a.ps.length).forEach(f=>{ctx.beginPath();f.ps.forEach((p,i)=>{let xx=x+75+k*150+(p[0]-(min[0]+max[0])/2)*scale,yy=y+155-(p[1]-(min[1]+max[1])/2)*scale;i?ctx.lineTo(xx,yy):ctx.moveTo(xx,yy)});ctx.closePath();ctx.fillStyle=f.color;ctx.fill()});ctx.fillStyle='#263c40';ctx.font='12px sans-serif';ctx.fillText(k?'SIDE':'FRONT',x+50+k*150,y+295)})
 });} """)
 page.locator('#audit').screenshot(path=str(OUT/'flip-model-audit.png'))
 (OUT/'flip-inspection-bounds.json').write_text(json.dumps(records,indent=2))
 source=(ROOT/'index.html').read_text(encoding='utf-8')
 assert not any(word in source.lower() for word in ['scanner','probe tracks','rotating ·','scan beam'])
 b.close()
 print(json.dumps({'manual_check':'passed','model_pose_viewport_checks':len(records),'errors':errors}))
 assert not errors