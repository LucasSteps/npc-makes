"""Regression: randomizing a low-level NPC must not freeze automatic rank at D."""
import tempfile
import threading
from http.server import ThreadingHTTPServer

from playwright.sync_api import sync_playwright, expect

from criador.server import Handler, Store
from criador.tests.browser_helpers import click, reveal


def draft(page):
    return page.evaluate("JSON.parse(localStorage.getItem('bingo.draft.v1'))")


def generate(page, action='generate'):
    with page.expect_response(lambda response: response.url.endswith('/api/generate')):
        click(page.locator(f'[data-action={action}]'))
    expect(page.locator('.loading-overlay')).to_have_count(0)


def set_level(page, level):
    page.locator('#cfg-level').fill(str(level))
    page.locator('#cfg-level').press('Tab')


def run():
    with tempfile.TemporaryDirectory() as directory:
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        server.store=Store(directory)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch(executable_path='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless=True)
                page=browser.new_page(viewport={'width':1440,'height':1000})
                errors=[]
                page.on('pageerror',lambda error:errors.append(str(error)))
                page.goto(f'http://127.0.0.1:{server.server_port}/#creator')
                page.locator('.sheet-header h2').wait_for()
                reveal(page.locator('#cfg-seed')).fill('RANK-REGRESSION')
                set_level(page,1)
                generate(page,'randomize')
                assert draft(page)['npc']['config']['rank']=='D'
                expect(page.locator('#cfg-rank')).to_have_value('Auto')

                # Automatic rank survives another generation and a draft reload.
                set_level(page,20)
                generate(page)
                n=draft(page)['npc']
                assert n['config']['rank']=='S'
                assert n['jutsuSelection']['maxRank']=='S'
                assert any(a['rank'] in 'BAS' for a in n['actions'][1:])
                expect(reveal(page.locator('.kit-composition'))).to_contain_text('Kit equilibrado')
                expect(page.locator('.kit-composition li')).to_have_count(5)
                expect(page.locator('.kit-composition')).to_contain_text('Ataque econômico')
                expect(page.locator('.kit-composition')).to_contain_text('Defesa')
                assert len(n['jutsuSelection']['rankCounts'])>1
                page.set_viewport_size({'width':390,'height':844})
                assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
                page.set_viewport_size({'width':1440,'height':1000})
                page.reload()
                page.locator('.sheet-header h2').wait_for()
                expect(page.locator('#cfg-rank')).to_have_value('Auto')
                set_level(page,9)
                with page.expect_response(lambda response: response.url.endswith('/api/recalculate')):
                    click(page.locator('[data-action=apply-config]'))
                page.wait_for_function("JSON.parse(localStorage.getItem('bingo.draft.v1')).npc.config.level===9")
                n=draft(page)['npc']
                assert n['config']['rank']=='B'
                assert any(a['rank'] in 'CB' for a in n['actions'][1:])

                # Explicit ranks and the rank lock remain valid user choices.
                reveal(page.locator('#cfg-rank')).select_option('D')
                click(page.locator('[data-action=lock][data-key=rank]'))
                set_level(page,20)
                generate(page,'randomize')
                expect(page.locator('#cfg-rank')).to_have_value('D')
                assert draft(page)['npc']['jutsuSelection']['maxRank']=='D'
                reveal(page.locator('#cfg-rank')).select_option('Auto')
                generate(page,'randomize')
                expect(page.locator('#cfg-rank')).to_have_value('Auto')
                assert draft(page)['npc']['config']['rank']=='S'
                click(page.locator('[data-action=lock][data-key=rank]'))
                reveal(page.locator('#cfg-rank')).select_option('D')
                generate(page,'randomize')
                expect(page.locator('#cfg-rank')).to_have_value('Auto')
                assert draft(page)['npc']['config']['rank']=='S'
                assert not errors,errors
                # Restrictive disciplines expose unmet tactical goals in the sheet.
                reveal(page.locator('#cfg-jutsuStyle')).select_option('Genjutsu')
                page.locator('#cfg-role').select_option('Controller')
                generate(page)
                expect(page.locator('.kit-composition .notice').filter(has_text='Mobilidade:')).to_be_visible()
                assert not errors,errors
                browser.close()
                print('PASS: rank progression, balanced kit, mobile layout, missing-role notices, recalculation, reload and locks.')
        finally:
            server.shutdown()
            server.server_close()


if __name__=='__main__':
    run()
