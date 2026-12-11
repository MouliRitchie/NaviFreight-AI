"""Optional real HTTP smoke test. Uses local browser transport, not the offline harness."""
from pathlib import Path
import subprocess,sys,time,urllib.request,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
url='http://127.0.0.1:18765'
proc=subprocess.Popen([sys.executable,'app.py','--no-browser','--port','18765'],cwd=ROOT)
try:
    for _ in range(50):
        try:
            with urllib.request.urlopen(url+'/api/ports',timeout=1) as r: assert r.status==200
            break
        except OSError: time.sleep(.2)
    else: raise RuntimeError('Local server unreachable')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox']); page=browser.new_page(reduced_motion='reduce'); errors=[]; page.on('pageerror',lambda e:errors.append(str(e))); page.goto(url); page.wait_for_selector('text=Available maritime intelligence')
        for name,selector in [('freight','#voyageForm'),('vessels','#screenForm'),('risk','#delayForm'),('plan','#planForm'),('settings','#theme'),('data','text=Source register')]:
            page.locator(f'[data-page={name}]').click(); page.wait_for_selector(selector)
        assert not errors,errors; print('HTTP browser smoke test passed'); browser.close()
finally:
    proc.terminate(); proc.wait(timeout=10)
