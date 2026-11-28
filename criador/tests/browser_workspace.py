"""Import discovery, disclosure menus and archive layout in an isolated database."""
import argparse
import json
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from criador.server import Handler, Store

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).parent / 'resultados'
EDGE = 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'


def run(package):
    payload = json.loads(package.read_text(encoding='utf-8'))
    npc_count = len(payload.get('npcs', [])) if 'npcs' in payload else 1
    encounter_count = len(payload.get('encounters', []))
    with tempfile.TemporaryDirectory() as temp:
        server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        server.store = Store(temp)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f'http://127.0.0.1:{server.server_port}'
        try:
            with sync_playwright() as p:
                browser = p.chromium.launch(executable_path=EDGE, headless=True)
                page = browser.new_page(viewport={'width': 1440, 'height': 1000})
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                page.goto(url)
                page.locator('.sheet-header h2').wait_for()
                expect(page.locator('[data-action=generate]')).to_be_in_viewport()
                # The same import entry is visible from every page.
                for route in ('creator', 'library', 'encounters', 'rules', 'catalog'):
                    page.locator(f'[data-nav={route}]').click()
                    expect(page.locator(f'[data-nav={route}]')).to_have_attribute('aria-current', 'page')
                    expect(page.locator('[data-nav].active')).to_have_count(1)
                    expect(page.get_by_role('button', name='Importar JSON')).to_be_visible()
                with page.expect_file_chooser() as picker:
                    page.get_by_role('button', name='Importar JSON').click()
                picker.value.set_files(str(package))
                expect(page.locator('#library-count')).to_have_text(str(npc_count))
                assert len(server.store.all()) == npc_count
                assert len(server.store.all_encounters()) == encounter_count
                if encounter_count:
                    page.locator('[data-nav=encounters]').click()
                    page.get_by_role('button', name='Encontros salvos', exact=True).click()
                    expect(page.locator('#enc-archive-cards .npc-card')).to_have_count(encounter_count)
                    page.locator('[data-enc=open]').first.click()
                    page.locator('.encounter-hero').wait_for()
                page.locator('[data-nav=library]').click()
                expect(page.locator('.npc-card')).to_have_count(npc_count)
                # Filters expand without covering the first record, and can be reset.
                page.locator('.library-filters > summary').click()
                fields = page.locator('.filter-fields').bounding_box()
                first = page.locator('.npc-card').first.bounding_box()
                assert fields['y'] + fields['height'] <= first['y']
                page.locator('#library-class').select_option('Solo')
                expect(page.get_by_role('button', name='Limpar filtros')).to_be_visible()
                page.get_by_role('button', name='Limpar filtros').click()
                expect(page.locator('.npc-card')).to_have_count(npc_count)
                page.locator('.library-filters > summary').press('Escape')
                if page.locator('.library-filters').get_attribute('open') is not None:
                    page.locator('.library-filters > summary').click()
                # The record name opens the sheet; secondary tools work by keyboard.
                page.locator('[data-action=open-npc]').first.click()
                page.locator('.sheet-header h2').wait_for()
                menu = page.locator('.sheet-menu > summary')
                menu.focus()
                menu.press('Enter')
                expect(page.locator('[data-action=export]')).to_be_visible()
                menu.press('Escape')
                expect(page.locator('[data-action=export]')).not_to_be_visible()
                expect(menu).to_be_focused()
                menu.click()
                page.locator('.sheet-header h2').click()
                expect(page.locator('[data-action=export]')).not_to_be_visible()
                # All responsive breakpoints include archive and open menus.
                for route in ('creator', 'library', 'encounters', 'catalog', 'rules'):
                    page.locator(f'[data-nav={route}]').click()
                    for width in (320, 390, 650, 768, 900, 1024, 1280, 1440):
                        page.set_viewport_size({'width': width, 'height': 900})
                        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), (route, width)
                        if route == 'library':
                            summary = page.locator('.npc-card .action-menu > summary').first
                            summary.click()
                            box = page.locator('.npc-card .menu-items').first.bounding_box()
                            assert box['x'] >= 0 and box['x'] + box['width'] <= width
                            summary.press('Escape')
                        elif route in ('creator', 'encounters'):
                            for summary in page.locator('.action-menu > summary').all():
                                summary.click()
                                menu_box = summary.locator('xpath=..').locator('.menu-items')
                                expect(menu_box).to_be_visible()
                                page.wait_for_function("()=>[...document.querySelectorAll('.action-menu[open] .menu-items')].every(el=>{const r=el.getBoundingClientRect();return r.left>=0&&r.right<=innerWidth;})")
                                summary.press('Escape')
                # Invalid files must leave all imported records intact.
                with page.expect_file_chooser() as picker:
                    page.get_by_role('button', name='Importar JSON').click()
                picker.value.set_files({'name': 'invalid.json', 'mimeType': 'application/json', 'buffer': b'{invalid'})
                expect(page.get_by_text('Este arquivo não contém JSON válido.', exact=True)).to_be_visible()
                assert len(server.store.all()) == npc_count
                assert len(server.store.all_encounters()) == encounter_count
                page.locator('[data-nav=library]').click()
                page.locator('.npc-card').first.wait_for()
                page.locator('#toasts').evaluate('(el)=>el.replaceChildren()')
                page.mouse.move(0, 0)
                page.screenshot(path=str(OUT / 'interface-arquivo-desktop.png'))
                page.set_viewport_size({'width': 390, 'height': 844})
                page.screenshot(path=str(OUT / 'interface-arquivo-mobile.png'))
                assert not errors, errors
                browser.close()
                print(f'PASS: import button on five pages, {npc_count} NPCs and {encounter_count} encounters imported, filter layout/reset, keyboard menus, eight widths, invalid JSON preserved data. No JS errors.')
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--package', type=Path, default=ROOT / 'exemplos/npc-importacao-ia.json')
    run(parser.parse_args().package)
