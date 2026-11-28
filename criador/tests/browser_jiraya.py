"""Jiraya controls, real source references, manual changes and draft migrations."""
import json
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from criador import engine, encounters
from criador.server import Handler, Store

OUT=Path(__file__).parent/'resultados'


def draft(page):
    return page.evaluate("JSON.parse(localStorage.getItem('bingo.draft.v1')).npc")


def run():
    with tempfile.TemporaryDirectory() as directory:
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler);server.store=Store(directory)
        threading.Thread(target=server.serve_forever,daemon=True).start()
        url=f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as p:
                browser=p.chromium.launch(executable_path='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless=True)
                page=browser.new_page(viewport={'width':1440,'height':1000});errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(url);page.locator('.sheet-header h2').wait_for()
                assert draft(page)['config']['jutsuSource']=='jiraya'
                page.locator('.config-panel .jutsu-options>summary').click()
                page.locator('#cfg-jutsuStyle').select_option('Bukijutsu')
                page.locator('#cfg-jutsuCount').select_option('3')
                page.locator('[data-action=generate]').click()
                expect(page.locator('.jutsu-notice')).to_contain_text('0/3')
                expect(page.locator('#cfg-jutsuWeapons')).to_be_visible()
                page.locator('#cfg-jutsuWeapons').check()
                page.locator('[data-action=generate]').click()
                expect(page.locator('.jutsu-notice')).to_contain_text('3/3')
                assert all(a['type']=='Bukijutsu' for a in draft(page)['actions'][1:])
                page.locator('[data-nav=catalog]').click()
                page.locator('#catalog-search').fill('Fire Release: Fireball')
                expect(page.locator('.catalog-card')).to_have_count(1)
                page.locator('.catalog-card').click()
                link=page.locator('#modal a[href="/source/jiraya#page=86"]')
                expect(link).to_be_visible()
                expect(page.locator('#modal .jutsu-description')).to_contain_text('4d6+4 de dano de fogo')
                expect(page.locator('#modal .jutsu-summary')).to_have_text('4d6+4 - REF')
                expect(page.locator('#modal .original-text')).not_to_be_visible()
                page.locator('#modal .jutsu-original>summary').click()
                expect(page.locator('#modal .original-text')).to_contain_text('4d6+4 Fire Damage')
                page.screenshot(path=str(OUT/'jiraya-catalogo.png'),full_page=True)
                page.locator('[data-action=catalog-add]').click()
                expect(page.locator('#modal')).not_to_be_visible()
                page.locator('[data-nav=creator]').click()
                card=page.locator('.action-card').filter(has=page.locator('h4',has_text='Liberação de Fogo: Bola de Fogo'))
                card.locator(':scope > summary').click()
                expect(card.locator('.action-meta .jutsu-summary')).to_have_text('4d6+4 - REF')
                expect(card.locator('.jutsu-description')).to_contain_text('4d6+4 de dano de fogo')
                expect(card.locator('.jutsu-original .original-text')).not_to_be_visible()
                expect(card.locator('.book-chip')).to_have_text('Jutsu do Jiraya')
                expect(card.locator('[data-action=spend-cp]')).to_contain_text('5 CP')
                before=draft(page)['combat']['cp'];card.locator('[data-action=spend-cp]').click()
                page.wait_for_function('(cp)=>JSON.parse(localStorage.getItem("bingo.draft.v1")).npc.combat.cp===cp',arg=before-5)
                expect(card.locator('a[href="/source/jiraya#page=86"]')).to_be_visible()
                card.locator('.jutsu-original>summary').click()
                expect(card.locator('.jutsu-original .original-text')).to_contain_text('4d6+4 Fire Damage')
                page.screenshot(path=str(OUT/'jiraya-ficha-desktop.png'),full_page=True)
                for width in (320,360,390,768,1024,1440):
                    page.set_viewport_size({'width':width,'height':850})
                    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),width
                page.set_viewport_size({'width':390,'height':844})
                page.screenshot(path=str(OUT/'jiraya-ficha-mobile.png'),full_page=True)
                page.set_viewport_size({'width':1440,'height':1000})
                card.locator('[data-studio=edit-resource]').click()
                page.locator('#resource-form [name=name]').fill('Minha variação de Fireball')
                page.locator('#resource-form [name=cost]').fill('7')
                page.locator('[data-studio=save-resource]').click()
                page.locator('[data-action=save]').click()
                page.get_by_text('NPC salvo no arquivo deste computador.',exact=True).wait_for()
                saved=next(a for a in draft(page)['actions'] if a.get('catalogId')=='jiraya-0360')
                assert saved['sourceKind']=='custom' and saved['cost']==7
                assert 'quickSummary' not in saved and 'translationVersion' not in saved
                page.reload();page.locator('.sheet-header h2').wait_for()
                expect(page.locator('.action-card').filter(has_text='Minha variação de Fireball').locator('.book-chip')).to_have_count(0)
                # 2.1 book drafts gain Portuguese presentation without rerolling or resetting resources.
                old=engine.generate({'seed':'PT-DRAFT','config':{'element':'Fogo'}})
                old['combat'].update(hp=2,cp=1);old['notes']='Reservas e notas preservadas'
                for action in old['actions']:
                    if action.get('sourceKind')=='book':
                        action['name']=action['originalName'];action['description']=action['originalText']
                        for key in ['translationVersion','quickSummary','originalDescription']:action.pop(key,None)
                page.close();page=browser.new_page(viewport={'width':1440,'height':1000})
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.add_init_script('localStorage.setItem("bingo.draft.v1",JSON.stringify('+json.dumps({'npc':old,'config':old['config']})+'));')
                page.goto(url);page.locator('.sheet-header h2').wait_for()
                updated=draft(page)
                assert updated['actions'][1]['translationVersion']=='pt-1'
                assert updated['seed']==old['seed'] and updated['combat']==old['combat'] and updated['notes']==old['notes']
                # A legacy draft gets a visible migration, without losing the author's resources.
                old=engine.generate({'seed':'OLD-NPC','config':{'jutsuSource':'freeform','role':'Striker'}})
                old['config'].pop('jutsuSource');old['notes']='Notas preservadas'
                old['actions'].append(dict(id='custom',name='Minha ação',description='Meu texto',review='manual'))
                page.close();page=browser.new_page(viewport={'width':1440,'height':1000})
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.add_init_script('localStorage.setItem("bingo.draft.v1",JSON.stringify('+json.dumps({'npc':old,'config':old['config']})+'));')
                page.goto(url);page.locator('[data-action=upgrade-jutsus]').click()
                expect(page.locator('[data-action=upgrade-jutsus]')).to_have_count(0)
                updated=draft(page)
                assert updated['notes']=='Notas preservadas' and updated['actions'][-1]['id']=='custom'
                assert 'Guarda de chakra' not in updated['tactics']
                # Existing encounters can be upgraded as a group; new options are propagated.
                oldenc=encounters.generate({'seed':'OLD-ENC','config':{'party':[{'level':8}]*4,'jutsuSource':'freeform'}})
                for n in oldenc['npcs']:n['config'].pop('jutsuSource')
                page.close();page=browser.new_page(viewport={'width':1440,'height':1000})
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.add_init_script('localStorage.setItem("bingo.encounters.v1",JSON.stringify('+json.dumps({'encounter':oldenc,'config':oldenc['config']})+'));')
                page.goto(url+'/#encounters')
                page.locator('[data-enc=upgrade-jutsus]').click()
                expect(page.locator('[data-enc=upgrade-jutsus]')).to_have_count(0)
                updated=page.evaluate('JSON.parse(localStorage.getItem("bingo.encounters.v1")).encounter')
                assert all(n['config']['jutsuSource']=='jiraya' for n in updated['npcs'])
                assert updated['analysis']==oldenc['analysis']
                page.locator('.encounter-config .jutsu-options>summary').click()
                page.locator('#enc-jutsuStyle').select_option('Genjutsu')
                page.locator('#enc-jutsuCount').select_option('2')
                page.locator('#enc-jutsuSealing').check()
                page.locator('[data-enc=generate]').click()
                page.wait_for_function('()=>JSON.parse(localStorage.getItem("bingo.encounters.v1")).encounter.config.jutsuStyle==="Genjutsu"')
                updated=page.evaluate('JSON.parse(localStorage.getItem("bingo.encounters.v1")).encounter')
                assert all(n['config']['jutsuSealing'] and n['config']['jutsuCount']==2 for n in updated['npcs'])
                page.locator('.enc-npc>summary').first.click();page.locator('[data-enc=preview]').first.click()
                page.locator('#modal details.disclosure:not(.jutsu-notice)').nth(1).locator(':scope > summary').click()
                action=page.locator('#modal details.disclosure:not(.jutsu-notice)').nth(1)
                expect(action.locator('.jutsu-summary')).to_be_visible()
                expect(action.locator('.translation-label')).to_have_text('Português · tradução assistida')
                action.locator('.jutsu-original>summary').click()
                expect(action.locator('.original-text')).to_be_visible()
                expect(page.locator('#modal a[href^="/source/jiraya"]')).to_have_count(2)
                page.screenshot(path=str(OUT/'jiraya-encontro.png'),full_page=True)
                assert not errors,errors
                browser.close()
                print('PASS: Jiraya selection, equipment filters, Fireball source/cost, catalogue, custom provenance, NPC/encounter migration, encounter settings, six widths. No JS errors.')
        finally:
            server.shutdown();server.server_close()


if __name__=='__main__':run()
