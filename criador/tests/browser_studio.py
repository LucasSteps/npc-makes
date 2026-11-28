"""Fluxos do estúdio 2.0 em Edge, banco temporário e viewport real."""
import json
from criador.tests.browser_helpers import click, reveal
import tempfile
import threading
from pathlib import Path
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect
from criador.server import Store, Handler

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
                page=browser.new_page(viewport={'width':1440,'height':1000});page.set_default_timeout(12000)
                errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(url);page.locator('.sheet-header h2').wait_for()
                assert page.evaluate('getComputedStyle(document.documentElement).colorScheme')=='dark'
                assert page.locator('[data-nav]').count()==5
                original=page.evaluate("JSON.parse(localStorage.getItem('bingo.draft.v1')).npc")
                # Templates survive reload and deletion can be undone.
                click(page.locator('[data-studio=models][data-kind=npc]'))
                page.locator('#model-form input').fill('Infiltradores da fronteira')
                page.locator('[data-studio=save-model]').click();page.locator('[data-studio=use-model]').wait_for()
                page.locator('[data-studio=delete-model]').click()
                page.locator('[data-action=undo-model-delete]').click();page.locator('[data-studio=use-model]').wait_for()
                page.locator('[data-action=close-modal]').first.click();page.reload();page.locator('.sheet-header h2').wait_for()
                click(page.locator('[data-studio=models][data-kind=npc]'));expect(page.locator('[data-studio=use-model]')).to_have_count(1)
                page.locator('[data-studio=use-model]').click()
                # Narrative rolls preserve the whole mechanical sheet, with undo and redo.
                click(page.locator('[data-studio=identity]'));page.locator('#identity-form [name=seed]').fill('NARRATIVA-2')
                page.locator('[data-studio=roll-identity]').click();expect(page.locator('#modal')).not_to_be_visible()
                after=page.evaluate("JSON.parse(localStorage.getItem('bingo.draft.v1')).npc")
                for key in ('stats','actions','traits','combat'):assert after[key]==original[key],key
                click(page.locator('[data-studio=undo][data-kind=npc]'));expect(page.locator('.sheet-header h2')).to_have_text(original['name'])
                click(page.locator('[data-studio=redo][data-kind=npc]'));expect(page.locator('.sheet-header h2')).to_have_text(after['name'])
                # Full resource customization stays manual after recalculation.
                page.locator('[data-studio=edit-resource]').first.click()
                page.locator('#resource-form [name=name]').fill('Lâmina ajustada')
                page.locator('#resource-form [name=damage]').fill('2d8+3')
                page.locator('#resource-form [name=description]').fill('Ataque personalizado: 2d8+3 de dano.')
                page.locator('[data-studio=save-resource]').click()
                page.locator('[data-action=apply-config]').click();page.get_by_text('Ficha recalculada. Reservas restauradas.',exact=True).wait_for()
                npc=page.evaluate("JSON.parse(localStorage.getItem('bingo.draft.v1')).npc")
                assert len([a for a in npc['actions'] if a['id']=='strike'])==1
                assert next(a for a in npc['actions'] if a['id']=='strike')['damage']=='2d8+3'
                page.locator('#sheet-filter').select_option('manual')
                assert page.locator('.action-card:visible').count()==1
                page.locator('#sheet-filter').select_option('');page.locator('#sheet-search').fill('inexistente')
                assert page.locator('.action-card:visible').count()==0
                page.locator('#sheet-search').fill('')
                # Campaign and tags survive saving, query and ordering.
                click(page.locator('[data-studio=metadata]'));page.locator('#metadata-form [name=campaign]').fill('Fronteira')
                page.locator('#metadata-form [name=tags]').fill('rival, ponte');page.locator('[data-studio=save-metadata]').click()
                page.locator('[data-action=save]').click();expect(page.locator('#draft-status')).to_contain_text('Salvo no arquivo local')
                click(page.locator('[data-studio=batch]'));page.locator('#batch-form [name=count]').fill('3')
                page.locator('#batch-form [name=seed]').fill('LOTE-UI');page.locator('[data-studio=generate-batch]').click()
                expect(page.locator('.batch-card')).to_have_count(3)
                with page.expect_download() as download:page.locator('[data-studio=export-batch]').click()
                path=Path(temp)/'lote.json';download.value.save_as(str(path));assert len(json.loads(path.read_text())['npcs'])==3
                page.locator('[data-studio=save-batch]').click();expect(page.locator('#library-count')).to_have_text('4')
                page.locator('[data-nav=library]').click();reveal(page.locator('[data-library-filter=campaign]')).select_option('Fronteira')
                expect(page.locator('.npc-card')).to_have_count(1)
                reveal(page.locator('[data-library-filter=campaign]')).select_option('');page.locator('[data-library-filter=sort]').select_option('name')
                page.locator('[data-select-npc]').nth(0).check();page.locator('[data-select-npc]').nth(1).check()
                page.locator('[data-studio=compare-library]').click();expect(page.locator('.comparison table th')).to_have_count(3)
                page.locator('[data-action=close-modal]').first.click()
                with page.expect_download() as download:page.locator('[data-studio=export-selection]').click()
                download.value.save_as(str(Path(temp)/'selection.json'))
                assert len(json.loads((Path(temp)/'selection.json').read_text())['npcs'])==2
                page.keyboard.press('Control+k');page.locator('#command-search').fill('Fronteira')
                page.locator('[data-studio=search-open][data-kind=npc]').click();page.locator('.sheet-header h2').wait_for()
                # Encounter creation, templates, manual roster, difficulty and narrative editing.
                page.locator('[data-nav=encounters]').click();click(page.locator('[data-studio=enc-preset][data-preset=patrol]'))
                expect(page.locator('#enc-composition')).to_have_value('squad')
                page.locator('#enc-enemyCount').select_option('3');page.locator('[data-enc=generate]').click()
                page.locator('.encounter-hero').wait_for();assert page.locator('.enc-npc').count()==3
                click(page.locator('[data-studio=models][data-kind=encounter]'));page.locator('#model-form input').fill('Patrulha padrão')
                page.locator('[data-studio=save-model]').click();page.locator('[data-studio=use-model]').click()
                page.locator('.enc-npc>summary').first.click();page.locator('[data-studio=clone-enemy]').first.click()
                expect(page.locator('.enc-npc')).to_have_count(4)
                click(page.locator('[data-studio=undo][data-kind=encounter]'));expect(page.locator('.enc-npc')).to_have_count(3)
                click(page.locator('[data-studio=redo][data-kind=encounter]'));expect(page.locator('.enc-npc')).to_have_count(4)
                page.locator('[data-studio=pick-npc]').click();page.locator('[data-studio=pick-use]').first.click()
                expect(page.locator('.enc-npc')).to_have_count(5)
                page.locator('.enc-npc>summary').last.click();page.locator('[data-studio=replace-enemy]').last.click()
                page.locator('[data-studio=pick-use]').last.click();expect(page.locator('.enc-npc')).to_have_count(5)
                old=page.evaluate("JSON.parse(localStorage.getItem('bingo.encounters.v1')).encounter")
                click(page.locator('[data-studio=enc-levels]'));page.locator('[data-studio=apply-levels]').click()
                expect(page.locator('#modal')).not_to_be_visible()
                new=page.evaluate("JSON.parse(localStorage.getItem('bingo.encounters.v1')).encounter")
                assert all(b['config']['level']==a['config']['level']+1 for a,b in zip(old['npcs'],new['npcs']))
                page.locator('[data-studio=edit-encounter]').click();page.locator('#scene-form [name=name]').fill('A ponte do silêncio')
                page.locator('#scene-form [name=campaign]').fill('Fronteira');page.locator('#scene-form [name=notes]').fill('Preparação reservada do mestre.')
                page.locator('[data-studio=scene-idea]').click();page.locator('[data-studio=use-scene-idea]').click()
                expect(page.locator('#scene-form [name=name]')).to_have_value('A ponte do silêncio')
                page.locator('[data-studio=save-scene]').click();expect(page.locator('.encounter-hero h2')).to_have_text('A ponte do silêncio')
                click(page.locator('[data-studio=rebalance]'));page.locator('#rebalance-form select').select_option('easy')
                page.locator('[data-studio=apply-rebalance]').click();expect(page.locator('#modal')).not_to_be_visible()
                expect(page.locator('.encounter-hero h2')).to_have_text('A ponte do silêncio')
                current=page.evaluate("JSON.parse(localStorage.getItem('bingo.encounters.v1')).encounter")
                assert current['config']['difficulty']=='easy' and 'Preparação reservada' in current['notes']
                page.locator('[data-enc=save]').click();expect(page.locator('#enc-status')).to_have_text('Salvo no arquivo local')
                page.reload();expect(page.locator('.encounter-hero h2')).to_have_text('A ponte do silêncio')
                assert len(server.store.all_models())==2
                # Real PDF artifact and text verification. Printing contains the GM's notes and every NPC.
                page.evaluate('window.print=()=>{}');click(page.locator('[data-studio=print-encounter]'))
                page.pdf(path=str(OUT/'encontro-escuro-impressao.pdf'),format='A4',print_background=True)
                import pymupdf as fitz
                doc=fitz.open(OUT/'encontro-escuro-impressao.pdf');printed='\n'.join(p.get_text() for p in doc)
                assert 'A ponte do silêncio' in printed and 'Preparação reservada' in printed
                for n in current['npcs']:assert n['name'] in printed
                page.evaluate("window.dispatchEvent(new Event('afterprint'))")
                # Short phone dialogs and all screens, with every disclosure expanded.
                for width in [320,360,390,650,768,900,1024,1280,1440,1920]:
                    page.set_viewport_size({'width':width,'height':900})
                    page.locator('main details:not(.action-menu)').evaluate_all('(xs)=>xs.forEach(x=>x.open=true)')
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),f'Encounter overflow {width}'
                page.set_viewport_size({'width':360,'height':568});page.locator('[data-studio=edit-encounter]').click()
                footer=page.locator('.modal-actions').bounding_box();assert footer['y']>=0 and footer['y']+footer['height']<=568
                page.locator('[data-action=close-modal]').first.click()
                page.set_viewport_size({'width':1440,'height':1000});page.locator('main details').evaluate_all('(xs)=>xs.forEach(x=>x.open=false)')
                page.evaluate('scrollTo(0,0)');page.locator('#toasts').evaluate('(e)=>e.replaceChildren()')
                page.screenshot(path=str(OUT/'studio-encontros-dark.png'))
                page.locator('[data-nav=creator]').click();page.evaluate('scrollTo(0,0)')
                page.screenshot(path=str(OUT/'studio-npc-dark.png'))
                page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(OUT/'studio-npc-mobile.png'),full_page=True)
                click(page.locator('[data-studio=models]'));expect(page.locator('[data-studio=use-model]')).to_have_count(1)
                page.locator('[data-action=close-modal]').first.click()
                page.locator('[data-studio=help]').click();page.locator('[data-studio=density]').click();assert page.locator('body.compact').count()==1
                page.reload();page.locator('.sheet-header h2').wait_for();assert page.locator('body.compact').count()==1
                backup=page.request.get(url+'/api/backup').json();assert len(backup['models'])==2 and len(backup['npcs'])==4 and len(backup['encounters'])==1
                imported=page.request.post(url+'/api/import',data=backup).json();assert imported=={'count':4,'encounters':1,'models':2}
                assert page.request.get(url+'/docs/melhorias').status==200
                assert not errors,errors
                browser.close()
                print('PASS: templates, batch, identity isolation, undo/redo, manual resources, tags, filters, comparison, quick search, manual encounter roster, level edits, narrative, rebalance, save/reload, PDF, 10 widths, short dialogs, compact preference, complete backup. No JS errors.')
        finally:server.shutdown();server.server_close();thread.join()


if __name__=='__main__':run()
