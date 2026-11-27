"""Optional Chromium smoke test: pip install playwright, install Chromium or set CHROMIUM_PATH."""
import os, threading, functools
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from playwright.sync_api import sync_playwright
server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(SimpleHTTPRequestHandler,directory=str(Path(__file__).parent)))
threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
    options={'headless':True,'args':['--no-sandbox']}
    if os.getenv('CHROMIUM_PATH'): options['executable_path']=os.environ['CHROMIUM_PATH']
    browser=p.chromium.launch(**options)
    page=browser.new_page(viewport={'width':440,'height':900},device_scale_factor=1)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(f'http://127.0.0.1:{server.server_port}/play.html')
    for i in range(3): page.click('#brew');page.click('#sell')
    assert '3/3' in page.locator('#quest').inner_text()
    page.click('#claimSales');assert page.locator('#claimSales').is_disabled()
    page.click('#upgrade');page.click('#claimUpgrade');assert page.locator('#claimUpgrade').is_disabled()
    page.click('#save');assert '成功' in page.locator('#msg').inner_text()
    page.click('#next');assert '2' in page.locator('#day').inner_text()
    page.click('#load');assert '1' in page.locator('#day').inner_text()
    canvas=page.locator('#map');box=canvas.bounding_box();canvas.click(position={'x':box['width']*9.5/20,'y':box['height']*6.5/12});page.wait_for_timeout(3200);page.click('#portal');assert '成功' in page.locator('#msg').inner_text()
    page.click('#portal');assert '成功' in page.locator('#msg').inner_text()
    assert not errors,errors
    if os.getenv('SCREENSHOT_PATH'):page.screenshot(path=os.environ['SCREENSHOT_PATH'],full_page=True)
    browser.close();print('PASS Chromium: craft, sale, reward, upgrade, save/load, click-to-move, portal roundtrip; no page errors')
