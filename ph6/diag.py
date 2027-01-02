# which answers does the page get? prints only status codes and file names
import os,re,collections
from playwright.sync_api import sync_playwright
U=os.environ['APPU']
with sync_playwright() as p:
    for eng,dev in(('chromium','Pixel 5'),('webkit','iPhone 13')):
        for tr in(1,2):
            b=p.webkit.launch() if eng=='webkit' else p.chromium.launch(channel='chrome');d=dict(p.devices[dev]);d.pop('default_browser_type',None);c=b.new_context(**d);g=c.new_page();S=[];E=[]
            c.on('response',lambda r:S.append((r.status,r.url.split('?')[0].split('/')[-1][:30],r.headers.get('cf-mitigated',''),r.headers.get('server','')[:12])));c.on('requestfailed',lambda r:E.append((r.url.split('?')[0].split('/')[-1][:30],str(r.failure)[:60])));g.on('console',lambda m:E.append((m.type,re.sub(r'https?://\S+','URL',m.text)[:120])) if m.type in('error','warning') else 0)
            try:g.goto(U,timeout=60000)
            except Exception as e:E.append(('goto',str(e).split('\n')[0][:80]))
            g.wait_for_timeout(25000)
            try:z=g.evaluate("(async()=>({sw:'serviceWorker' in navigator,ctl:!!(navigator.serviceWorker&&navigator.serviceWorker.controller),regs:navigator.serviceWorker?(await navigator.serviceWorker.getRegistrations()).map(r=>[!!r.installing,!!r.waiting,!!r.active]):0,app:typeof APP,n:document.querySelectorAll('[data-l]').length,txt:document.body.innerText.slice(0,120)}))()")
            except Exception as e:z=str(e)[:100]
            print('DIAG',eng,tr,z,collections.Counter(S).most_common(14),E[:8],flush=True);b.close()
