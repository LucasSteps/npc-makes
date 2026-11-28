"""Testes de uso com navegador real. Requer pip install playwright (só desenvolvimento)."""
import json
from criador.tests.browser_helpers import click, reveal
import tempfile
import threading
from pathlib import Path
from http.server import ThreadingHTTPServer
from playwright.sync_api import sync_playwright, expect
from criador.server import Handler, Store

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / 'criador/tests/resultados'
ARTIFACTS.mkdir(exist_ok=True)


def run():
    with tempfile.TemporaryDirectory() as directory:
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        server.store = Store(directory)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        url = f'http://127.0.0.1:{server.server_port}'
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', headless=True)
            page = browser.new_page(viewport={'width':1440,'height':1050}, device_scale_factor=1)
            errors = []
            page.on('pageerror', lambda e: errors.append(str(e)))
            page.goto(url+'/#creator')
            page.locator('.sheet-header h2').wait_for()
            page.screenshot(path=str(ARTIFACTS / 'criador-desktop.png'), full_page=True)
            print('BOOT', page.locator('.sheet-header h2').inner_text())
            # Seed determinism and locking level/class.
            page.locator('.config-panel .advanced').evaluate('(el)=>el.open=true')
            page.locator('#cfg-seed').fill('SEMENTE-TESTE')
            page.locator('[data-action=generate]').click()
            page.get_by_text('NPC gerado. Sua ficha está pronta.', exact=True).wait_for()
            name = page.locator('.sheet-header h2').inner_text()
            page.locator('.config-panel .advanced').evaluate('(el)=>el.open=true')
            page.locator('#cfg-seed').fill('SEMENTE-TESTE')
            page.locator('[data-action=generate]').click()
            expect(page.locator('.loading-overlay')).to_have_count(0)
            assert page.locator('.sheet-header h2').inner_text() == name
            page.locator('[data-action=randomize]').click()
            page.get_by_text('Novo NPC sorteado.', exact=True).wait_for()
            assert page.locator('#cfg-level').input_value() == '8'
            assert page.locator('#cfg-class').input_value() == 'Standard'
            page.locator('[data-action=undo-generation]').last.click()
            assert page.locator('.sheet-header h2').inner_text() == name
            # Editing and storing a character; HTML remains literal.
            page.locator('[data-action=edit-story]').click()
            page.locator('#story-name').fill('Kaori <Teste> Uchiha')
            page.locator('#story-secret').fill('Uma carta sob o assoalho.')
            page.locator('[data-action=save-story]').click()
            assert page.locator('.sheet-header h2').inner_text() == 'Kaori <Teste> Uchiha'
            page.locator('[data-action=save]').click()
            page.get_by_text('NPC salvo no arquivo deste computador.', exact=True).wait_for()
            page.reload()
            page.locator('.sheet-header h2').wait_for()
            assert page.locator('.sheet-header h2').inner_text() == 'Kaori <Teste> Uchiha'
            # Combat tracking and dice.
            page.locator('#tab-combat').click()
            page.locator('#amount-tempHp').fill('7')
            page.locator('[data-action=temp-hp]').click()
            hp = int(page.locator('.resource.health strong').inner_text().split('/')[0])
            page.locator('#amount-hp').fill('12')
            page.locator('[data-key=hp][data-op=minus]').click()
            assert int(page.locator('.resource.health strong').inner_text().split('/')[0]) == hp-5
            page.locator('[data-action=add-condition]').click()
            assert page.locator('.condition-pill').count() == 1
            page.locator('[data-action=custom-roll]').click()
            page.locator('#custom-dice').fill('1d20+6')
            page.locator('[data-action=do-custom-roll]').click()
            page.locator('.dice-result').wait_for()
            assert 7 <= int(page.locator('.dice-result').inner_text()) <= 26
            page.locator('[data-action=close-dice]').click()
            # Full catalogue, search and manual addition.
            page.locator('[data-nav=catalog]').click()
            page.locator('.catalog-card').first.wait_for()
            page.locator('#catalog-search').fill('fire')
            page.wait_for_timeout(450)
            page.locator('.catalog-card').first.click()
            page.locator('[data-action=catalog-add]').click()
            page.locator('[data-nav=creator]').click()
            page.locator('#tab-sheet').click()
            assert page.locator('[data-action=remove-action]').count() == 1
            # Manual action and modified attributes.
            page.locator('[data-action=manual-action]').click()
            page.locator('#action-name').fill('Selo de teste')
            page.locator('#action-description').fill('Uma técnica de teste para a mesa.')
            page.locator('#action-damage').fill('2d6+3')
            page.locator('[data-action=save-action]').click()
            page.locator('#tab-calculations').click()
            page.locator('[data-action=edit-attributes]').click()
            page.locator('#attr-con').fill('5')
            page.locator('[data-action=save-attributes]').click()
            page.locator('#tab-sheet').click()
            assert page.locator('.attribute .mod').nth(2).inner_text() == '+5'
            assert page.locator('[data-action=remove-action]').count() == 2
            page.locator('[data-action=save]').click()
            page.wait_for_timeout(250)
            # Export both formats, import as a copy.
            click(page.locator('[data-action=export]'))
            with page.expect_download() as download_info:
                page.locator('[data-action=export-json]').click()
            exported = Path(directory) / 'npc.json'
            download_info.value.save_as(str(exported))
            assert json.loads(exported.read_text(encoding='utf-8'))['name'] == 'Kaori <Teste> Uchiha'
            click(page.locator('[data-action=export]'))
            with page.expect_download() as md_info:
                page.locator('[data-action=export-md]').click()
            md_path = Path(directory) / 'npc.md'
            md_info.value.save_as(str(md_path))
            assert 'Uma carta sob o assoalho.' in md_path.read_text(encoding='utf-8')
            page.locator('[data-nav=library]').click()
            page.locator('.npc-card').wait_for()
            page.locator('[data-action=favorite]').click()
            page.wait_for_timeout(200)
            assert page.locator('.favorite.on').count() == 1
            click(page.locator('[data-action=duplicate]'))
            expect(page.locator('.npc-card')).to_have_count(2)
            click(page.locator('[data-action=delete]').last)
            expect(page.locator('.npc-card')).to_have_count(1)
            page.locator('[data-action=undo-delete]').click()
            expect(page.locator('.npc-card')).to_have_count(2)
            page.locator('#import-file').set_input_files(str(exported))
            expect(page.locator('.npc-card')).to_have_count(3)
            page.screenshot(path=str(ARTIFACTS/'arquivo-desktop.png'), full_page=True)
            # A fresh context sees saved records through SQLite, not localStorage.
            fresh = browser.new_page()
            fresh.goto(url+'/#library')
            expect(fresh.locator('.npc-card')).to_have_count(3)
            fresh.close()
            # Rules and source access.
            page.locator('[data-nav=rules]').click()
            page.locator('.rules-table').wait_for()
            assert page.request.get(url+'/docs/perfil').status == 200
            assert page.request.get(url+'/source/pack').status == 200
            # Solo gates: depleted chakra recovers, no HP reset or damage loss.
            page.locator('[data-nav=creator]').click()
            click(page.locator('[data-key=boss]'))
            expect(page.locator('.loading-overlay')).to_have_count(0)
            expect(page.locator('#cfg-class')).to_have_value('Solo')
            page.locator('#tab-combat').click()
            max_hp=int(page.locator('.resource.health strong').inner_text().split('/')[1])
            max_cp=int(page.locator('.resource.chakra strong').inner_text().split('/')[1])
            first_gate=max_hp*60//100
            page.locator('#amount-cp').fill(str(max_cp))
            page.locator('[data-key=cp][data-op=minus]').click()
            page.locator('#amount-hp').fill(str(max_hp-first_gate))
            page.locator('[data-key=hp][data-op=minus]').click()
            page.locator('[data-action=gate]').click()
            expect(page.get_by_role('heading',name='Fase 2 de 3')).to_be_visible()
            assert int(page.locator('.resource.health strong').inner_text().split('/')[0]) == first_gate
            assert int(page.locator('.resource.chakra strong').inner_text().split('/')[0]) == max_cp*30//100
            page.locator('#amount-tenacity').fill('3')
            page.locator('[data-key=tenacity][data-op=minus]').click()
            page.locator('[data-action=next-turn]').click()
            assert page.locator('.resource.tenacity strong').inner_text().split('/')[0].strip() == '11'
            # Failed expenditure leaves resources and log unchanged.
            chakra_before=page.locator('.resource.chakra strong').inner_text()
            log_before=page.locator('.combat-log').inner_text()
            page.locator('#amount-cp').fill(str(max_cp+1))
            page.locator('[data-key=cp][data-op=minus]').click()
            expect(page.get_by_text('Reserva de CP insuficiente.',exact=True)).to_be_visible()
            assert page.locator('.resource.chakra strong').inner_text() == chakra_before
            assert page.locator('.combat-log').inner_text() == log_before
            page.locator('#amount-hp').fill(str(first_gate))
            page.locator('[data-key=hp][data-op=minus]').click()
            expect(page.locator('[data-action=gate]')).to_be_disabled()
            # Narrative-only generation and minimum level errors remain usable.
            page.locator('[data-action=kind][data-value=story]').click()
            page.locator('[data-action=generate]').click()
            expect(page.locator('.loading-overlay')).to_have_count(0)
            assert page.locator('.action-card').count() == 0
            page.locator('#cfg-level').fill('1')
            page.locator('[data-action=generate]').click()
            expect(page.get_by_text('Neste perfil, Elite começa no nível 3 e Solo no nível 5. Ajuste o nível ou a classe.',exact=True)).to_be_visible()
            page.locator('[data-nav=library]').click()
            page.locator('[data-action=open-npc]').first.click()
            expect(page.locator('.sheet-header h2')).to_be_visible()
            page.locator('#toasts').evaluate('(el)=>el.replaceChildren()')
            # Mobile views must not overflow horizontally.
            page.set_viewport_size({'width':390,'height':844})
            for tab in ['creator','library','catalog','rules']:
                page.locator(f'[data-nav={tab}]').click()
                page.wait_for_timeout(300)
                assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'), f'Overflow in {tab}'
                page.screenshot(path=str(ARTIFACTS/f'{tab}-mobile.png'), full_page=True)
            page.locator('[data-nav=creator]').click()
            page.locator('#tab-sheet').click()
            page.locator('#tab-sheet').press('ArrowRight')
            assert page.locator('#tab-story').get_attribute('aria-selected') == 'true'
            page.emulate_media(media='print')
            page.locator('#tab-sheet').evaluate("e=>e.click()")
            page.locator('.action-card').evaluate_all('(els)=>els.forEach(e=>e.open=true)')
            page.pdf(path=str(ARTIFACTS/'ficha-impressao.pdf'), format='A4', print_background=True)
            assert not errors, errors
            print('PASS: generation, determinism, locks, undo, edits, storage, reload, combat, dice, catalog, exports, import, favorites, copies, delete/restore, Solo gates, resource limits, narrative NPC, error recovery, rules, responsive, keyboard, print. No browser errors.')
            browser.close()
        server.shutdown()


if __name__ == '__main__': run()
