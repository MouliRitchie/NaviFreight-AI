"""Render the real interface using local files and real backend functions, without network sockets.
This is a browser-render harness, not a test of the local HTTP transport.
"""
from pathlib import Path
import base64,json,os,io
from playwright.sync_api import sync_playwright
import app, actual_data, ports, engine
ROOT=Path(__file__).resolve().parent
# Exercise actual HTTP handler using an in-memory socket-like stream.
class FakeSocket:
    def __init__(self,request): self.input=io.BytesIO(request); self.output=io.BytesIO()
    def makefile(self,mode,buffering=None): return self.input if 'r' in mode else self.output
    def sendall(self,data): self.output.write(data)
class Server:
    server_port=8765

def handle(path,method='GET',body=''):
    raw=body.encode(); req=f'{method} {path} HTTP/1.0\r\nHost: localhost\r\nContent-Type: application/json\r\nContent-Length: {len(raw)}\r\n\r\n'.encode()+raw
    sock=FakeSocket(req); app.Handler(sock,('127.0.0.1',0),Server()); head,data=sock.output.getvalue().split(b'\r\n\r\n',1); return {'status':int(head.split()[1]),'body':data.decode()}

def run():
    for path in ['/','/api/ports','/api/references','/app.js']:
        assert handle(path)['status']==200,path
    assert handle('/api/traffic','POST','{"port":"paradip"}')['status']==200
    assert handle('/api/traffic','POST','{"port":"invalid"}')['status']==400
    assert handle('/api/support','POST','{}')['status']==404
    assert handle('/api/missing')['status']==404
    print('In-memory HTTP handler checks: 8 PASS')
    static=ROOT/'static'; html=(static/'index.html').read_text(); css=(static/'style.css').read_text(); intro=(static/'intro.js').read_text(); js=(static/'app.js').read_text(); img='data:image/png;base64,'+base64.b64encode((static/'logo.png').read_bytes()).decode(); html=html.replace('/logo.png',img).replace('<link rel="stylesheet" href="/style.css">','<style>'+css+'</style>').replace('<script src="/intro.js"></script>', '<script>'+intro+'</script>').replace('<script src="/app.js"></script>', '<script>window.fetch=async (url,opts={})=>{const r=await window.localApi(url,opts.method||"GET",opts.body||"");return {ok:r.status>=200&&r.status<300,status:r.status,json:async()=>JSON.parse(r.body)}};</script><script>'+js+'</script>')
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox']); ctx=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce'); p=ctx.new_page(); errors=[]; p.on('pageerror',lambda e:errors.append(str(e))); p.expose_function('localApi',handle); p.set_content(html); p.wait_for_selector('text=Available maritime intelligence'); p.screenshot(path=str(ROOT/'screenshots/01_overview.png')); print('Overview: PASS')
        def go(name): p.locator(f'[data-page={name}]').click()
        go('freight'); p.wait_for_selector('text=Freight cost estimator'); assert p.locator('#voyageForm [name=cargo_t]').input_value()=='55000'; assert p.locator('#voyageForm [name=fuel_usd_t]').input_value()=='868';
        p.locator('#voyageForm .info').first.click(); assert p.locator('.info-popup').is_visible(); p.keyboard.press('Escape'); assert p.locator('.info-popup').count()==0
        p.locator('#voyageForm [data-clear]').click(); assert p.locator('#voyageForm [name=cargo_t]').input_value()=='55000' # default dismissal
        p.once('dialog',lambda d:d.accept()); p.locator('#voyageForm [data-clear]').click(); assert p.locator('#voyageForm [name=cargo_t]').input_value()==''
        go('overview'); go('freight'); assert p.locator('#voyageForm [name=cargo_t]').input_value()==''
        p.once('dialog',lambda d:d.accept()); p.locator('#voyageForm [data-reset]').click(); assert p.locator('#voyageForm [name=cargo_t]').input_value()=='55000'; assert p.locator('#origin').input_value()=='east-kalimantan'; print('Planning defaults, information, clear cancel/confirm, persistence, restore: PASS')
        p.locator('#rateReference summary').click(); p.wait_for_selector('text=Published route reference'); p.locator('#voyageForm .advanced summary').click(); p.select_option('#shipping','domestic'); assert p.locator('#rateReference').inner_text()==''; assert p.locator('text=No matching rate').count()==0
        values={'cargo_t':50000,'dwt_t':60000,'capacity_t':55000,'distance_nm':2400,'speed_kn':10,'waiting_days':2,'port_days':1,'hire_usd_day':10000,'fuel_t_day':20,'port_fuel_t_day':2,'fuel_usd_t':500,'port_charges_usd':20000,'extra_wait_days':2}
        for k,v in values.items(): p.fill('#voyageForm [name='+k+']',str(v))
        p.fill('#voyageForm [name=input_source]','QA calculation inputs only, not market observations'); p.locator('#voyageForm button.primary').click(); p.wait_for_selector('text=$253,000.00'); p.screenshot(path=str(ROOT/'screenshots/02_freight.png')); print('Freight reference and unmatched-route cost calculation: PASS')
        p.locator('.chart-point').first.focus(); assert 'Historical estimate' in p.locator('.chart-readout').inner_text(); p.locator('.chart-wrap').scroll_into_view_if_needed(); p.screenshot(path=str(ROOT/'screenshots/06_import_chart.png')); print('Chart tooltip and focus: PASS')
        go('vessels'); p.select_option('#berthPort','paradip'); assert p.locator('#screenForm [name=cargo_t]').input_value()=='50000'; assert not p.locator('#screenForm [name=cargo_confirmed]').is_checked(); p.locator('#screenForm button.primary').click(); p.wait_for_selector('text=Does not pass screening'); p.screenshot(path=str(ROOT/'screenshots/03_berths.png')); print('Berth selection: PASS')
        go('risk'); p.wait_for_selector('text=Next forecast week'); assert p.locator('text=Individual vessel idle time').count()==0; p.screenshot(path=str(ROOT/'screenshots/04_traffic.png')); p.select_option('#trafficPort','jnpa'); p.wait_for_selector('text=Mumbai + JNPA combined');
        for k,v in {'waiting_days':2,'hire_usd_day':10000,'port_fuel_t_day':2,'fuel_usd_t':500}.items(): p.fill('#delayForm [name='+k+']',str(v))
        p.locator('#delayForm button.primary').click(); p.wait_for_selector('text=$22,000.00'); print('Traffic and delay cost: PASS')
        go('plan'); p.wait_for_selector('text=Compare two time-charter scenarios'); assert p.locator('#planForm [name=a_name]').input_value()=='Scenario A'; assert not p.locator('#planForm [name=a_dimensions_confirmed]').is_checked(); p.locator('#planForm button.primary').click(); p.wait_for_selector('text=Lowest estimated cost:'); p.screenshot(path=str(ROOT/'screenshots/05_optimizer.png')); print('Plan form: PASS')
        assert p.locator('[data-page=support]').count()==0; print('Support removed: PASS')
        go('settings'); p.select_option('#theme','light'); assert p.locator('text=Planning inputs remain in USD.').count()==0; p.screenshot(path=str(ROOT/'screenshots/07_settings_light.png')); go('data'); p.wait_for_selector('text=Source register'); assert p.locator('text=Original sources and exclusions are documented').count()==0; print('Settings and source register: PASS')
        go('freight'); p.set_viewport_size({'width':390,'height':844}); p.screenshot(path=str(ROOT/'screenshots/08_mobile.png')); assert p.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'); print('Mobile layout: PASS'); assert not errors,errors; print('JS exceptions: 0'); browser.close()
if __name__=='__main__': run()
