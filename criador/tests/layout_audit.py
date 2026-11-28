"""Capture layouts and quantify clipping; uses an isolated temporary server."""
import tempfile
import threading
from pathlib import Path
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from criador.server import Handler, Store

def run():
    out=Path(__file__).parent/'resultados'
    with tempfile.TemporaryDirectory() as temp:
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler);server.store=Store(temp)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless=True)
            page=browser.new_page(viewport={'width':1280,'height':720})
            page.goto(f'http://127.0.0.1:{server.server_port}')
            page.locator('.sheet-header h2').wait_for()
            page.locator('.config-panel details').first.evaluate('(e)=>e.open=true')
            page.locator('.action-card').evaluate_all('(items)=>items.forEach(x=>x.open=true)')
            print('CONFIG',page.locator('.config-panel').bounding_box())
            page.screenshot(path=str(out/'layout-antes-1280.png'),full_page=True)
            # A real use action used to close the technique and cause the page to jump.
            guard=page.locator('.action-card').filter(has=page.locator('[data-action=spend-cp]')).last
            guard.locator('[data-action=spend-cp]').click()
            print('OPEN AFTER SPENDING',page.locator('.action-card[open]').count())
            page.set_viewport_size({'width':360,'height':640})
            page.locator('[data-action=edit-story]').click()
            print('MODAL',page.locator('#modal').bounding_box(),'FOOTER',page.locator('.modal-actions').bounding_box())
            page.screenshot(path=str(out/'layout-antes-modal.png'))
            browser.close()
        server.shutdown();server.server_close()

if __name__=='__main__':run()
