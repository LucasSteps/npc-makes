"""Encontros e regressões de layout, com banco e navegador isolados."""
import json
import tempfile
import threading
from pathlib import Path
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright,expect
from criador.server import Store,Handler

OUT=Path(__file__).parent/'resultados'
EDGE='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'

def run():
    with tempfile.TemporaryDirectory() as temp:
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler);server.store=Store(temp)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        url=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch(executable_path=EDGE,headless=True)
                page=browser.new_page(viewport={'width':1440,'height':900})
                errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(url+'/#creator');page.locator('.sheet-header h2').wait_for()
                page.locator('[data-action=expand-sheet]').click()
                count=page.locator('.action-card[open]').count()
                page.locator('[data-action=spend-cp]').last.click()
                expect(page.locator('.action-card[open]')).to_have_count(count)
                page.locator('#tab-story').click();page.locator('#tab-sheet').click()
                expect(page.locator('.action-card[open]')).to_have_count(count)
                page.locator('[data-action=focus-sheet]').click()
                expect(page.locator('.config-panel')).to_be_hidden()
                page.locator('[data-action=focus-sheet]').click()
                expect(page.locator('.config-panel')).to_be_visible()
                page.locator('[data-nav=encounters]').click()
                page.locator('#enc-form').wait_for()
                page.locator('#enc-players').fill('5');page.locator('#enc-players').press('Tab')
                page.locator('#enc-level').fill('10');page.locator('[data-enc=uniform-level]').click()
                page.locator('[data-enc-disclosure=party]>summary').click()
                page.locator('[data-party-level="0"]').fill('8');page.locator('[data-party-level="0"]').press('Tab')
                page.locator('[data-enc=difficulty][data-value=hard]').click()
                page.locator('#enc-composition').select_option('mixed')
                page.locator('[data-enc-disclosure=scene]>summary').click()
                page.locator('#enc-seed').fill('SQUAD-TESTE')
                page.locator('[data-enc=generate]').click()
                expect(page.locator('.encounter-hero')).to_be_visible()
                expect(page.locator('.encounter-hero .difficulty-badge')).to_have_text('Difícil')
                first=[x.inner_text() for x in page.locator('.roster-identity strong').all()]
                page.locator('[data-enc=generate]').click()
                page.get_by_text('Encontro gerado na dificuldade desejada.',exact=True).last.wait_for()
                assert [x.inner_text() for x in page.locator('.roster-identity strong').all()]==first
                page.locator('.enc-npc>summary').first.click()
                page.locator('[data-npc-level="0"]').fill('12')
                page.locator('[data-npc-class="0"]').select_option('Elite')
                page.locator('[data-npc-mod="0"]').select_option('1')
                page.locator('[data-enc=update]').first.click()
                expect(page.locator('[data-npc-level="0"]')).to_have_value('12')
                page.locator('[data-enc-disclosure=budget]>summary').click()
                expect(page.locator('.budget-details tbody tr').first.locator('td').nth(1)).to_have_text('14')
                original_count=page.locator('.enc-npc').count()
                page.locator('[data-enc=add]').click()
                expect(page.locator('.enc-npc')).to_have_count(original_count+1)
                page.locator('.enc-npc>summary').last.click()
                page.locator('[data-enc=remove]').last.click()
                expect(page.locator('.enc-npc')).to_have_count(original_count)
                page.locator('[data-action=undo-encounter]').last.click()
                expect(page.locator('.enc-npc')).to_have_count(original_count+1)
                page.locator('#enc-notes').fill('Emboscada junto à ponte. Saída pelo rio.')
                page.locator('[data-enc=save]').click()
                expect(page.locator('#enc-status')).to_have_text('Salvo no arquivo local')
                page.reload();page.locator('.encounter-hero').wait_for()
                expect(page.locator('#enc-players')).to_have_value('5')
                expect(page.locator('#enc-notes')).to_have_value('Emboscada junto à ponte. Saída pelo rio.')
                # Actual browser downloads and atomic import.
                page.locator('[data-enc=export]').click()
                with page.expect_download() as download:
                    page.locator('[data-enc=json]').click()
                json_path=Path(temp)/'encontro.json';download.value.save_as(str(json_path))
                exported=json.loads(json_path.read_text(encoding='utf-8'))
                assert exported['entity']=='encounter' and len(exported['config']['party'])==5
                page.locator('[data-enc=export]').click()
                with page.expect_download() as download:
                    page.locator('[data-enc=markdown]').click()
                md_path=Path(temp)/'encontro.md';download.value.save_as(str(md_path))
                assert all(n['name'] in md_path.read_text(encoding='utf-8') for n in exported['npcs'])
                page.locator('[data-enc=save-npcs]').click()
                expect(page.locator('#library-count')).to_have_text(str(len(exported['npcs'])))
                page.locator('[data-enc=archive]').click()
                expect(page.locator('#enc-archive-cards .npc-card')).to_have_count(1)
                page.locator('#import-file').set_input_files(str(json_path))
                expect(page.locator('#enc-archive-cards .npc-card')).to_have_count(2)
                page.locator('[data-enc=delete]').first.click()
                expect(page.locator('#enc-archive-cards .npc-card')).to_have_count(1)
                page.locator('[data-action=undo-encounter-delete]').click()
                expect(page.locator('#enc-archive-cards .npc-card')).to_have_count(2)
                fresh=browser.new_page();fresh.goto(url+'/#encounters')
                fresh.locator('[data-enc=archive]').click()
                expect(fresh.locator('#enc-archive-cards .npc-card')).to_have_count(2);fresh.close()
                page.locator('[data-enc=open]').first.click()
                page.locator('.enc-npc>summary').first.click()
                page.locator('[data-enc=preview]').first.click()
                page.locator('#modal details.disclosure:not(.jutsu-notice)').first.locator(':scope > summary').click()
                expect(page.locator('#modal details.disclosure:not(.jutsu-notice) > .disclosure-body').first).to_be_visible()
                page.locator('[data-enc=edit-npc]').click()
                expect(page.locator('.sheet-header h2')).to_have_text(exported['npcs'][0]['name'])
                page.locator('[data-nav=encounters]').click()
                # Display desired-vs-actual when a low-level Solo cannot fit.
                page.locator('#enc-players').fill('1');page.locator('#enc-players').press('Tab')
                page.locator('#enc-level').fill('1');page.locator('[data-enc=uniform-level]').click()
                page.locator('#enc-composition').select_option('boss')
                page.locator('[data-enc=difficulty][data-value=easy]').click()
                page.locator('[data-enc=generate]').click()
                expect(page.locator('.encounter-hero .difficulty-badge')).to_have_text('Mortal')
                expect(page.locator('.encounter-warning').first).to_contain_text('não atingiu')
                # Inspect all common breakpoints with every disclosure open.
                page.locator('[data-enc=archive]').click();page.locator('[data-enc=open]').first.click()
                for width in [320,360,390,650,768,900,1024,1280,1440,1920]:
                    page.set_viewport_size({'width':width,'height':800})
                    page.locator('#main details:not(.action-menu)').evaluate_all('(items)=>items.forEach(x=>x.open=true)')
                    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),f'encounter overflow {width}'
                    # Controls stay inside their card, including expanded inner grids.
                    bad=page.locator('#main input,#main select,#main button').evaluate_all('''els=>els.filter(el=>{
                        if(!el.getClientRects().length)return false;
                        const r=el.getBoundingClientRect();return r.left<0||r.right>innerWidth+1;
                    }).map(el=>el.id||el.textContent)''')
                    assert not bad,(width,bad)
                    if width in [390,1440]:
                        page.locator('#toasts').evaluate('(e)=>e.replaceChildren()')
                        page.screenshot(path=str(OUT/f'encontros-{width}.png'),full_page=True)
                # Short phone modal: action footer remains visible with long content.
                page.set_viewport_size({'width':360,'height':568})
                page.locator('[data-enc=preview]').first.click()
                page.locator('#modal details').evaluate_all('(items)=>items.forEach(x=>x.open=true)')
                footer=page.locator('.modal-actions').bounding_box()
                assert footer['y']>=0 and footer['y']+footer['height']<=568
                assert page.locator('.modal-body').evaluate('(e)=>e.scrollHeight>e.clientHeight')
                page.screenshot(path=str(OUT/'modal-encontro-mobile.png'))
                page.locator('[data-action=close-modal]').first.click()
                # Expanded NPC sheets and all tabs across the same breakpoints.
                page.locator('[data-nav=creator]').click()
                for width in [320,360,390,650,768,900,1024,1280,1440,1920]:
                    page.set_viewport_size({'width':width,'height':800})
                    page.locator('.config-panel .advanced').evaluate('(e)=>e.open=true')
                    for tab in ['sheet','story','combat','calculations']:
                        page.locator(f'#tab-{tab}').click()
                        page.locator('#sheet-wrap details:not(.action-menu)').evaluate_all('(items)=>items.forEach(x=>x.open=true)')
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),f'NPC overflow {width}: {tab}'
                    if width==1440:
                        page.locator('#tab-sheet').click()
                        page.locator('#toasts').evaluate('(e)=>e.replaceChildren()')
                        page.screenshot(path=str(OUT/'npc-layout-v2.png'),full_page=True)
                # Validate one returned backup includes both independent stores.
                backup=page.request.get(url+'/api/backup').json()
                assert len(backup['encounters'])==2 and len(backup['npcs'])==len(exported['npcs'])
                assert page.request.get(url+'/docs/encontros').status==200
                assert not errors,errors
                browser.close()
                print('PASS: encounter creation, party levels, difficulty, determinism, roster edits, budgets, undo, saves, reload, exports, imports, archive, fresh browser, NPC copies, impossible targets, 10 breakpoints, short-screen dialogs.')
        finally:server.shutdown();server.server_close();thread.join()

if __name__=='__main__':run()
