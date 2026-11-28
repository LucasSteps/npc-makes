"""Extrai evidências locais sem modificar os quatro arquivos originais.

Requer Python 3.11+ e PyMuPDF. Execute a partir da raiz do projeto.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "pesquisa" / "fontes"
NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


def save_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    inventory = []
    aliases = {"Official": "kage", "Naruto": "bingo", "Bingo": "pack1"}
    for path in sorted(ROOT.glob("*.pdf")):
        alias = aliases[path.name.split()[0]]
        doc = pymupdf.open(path)
        pages = []
        for index, page in enumerate(doc):
            pages.append({"pdf_page": index + 1, "text": page.get_text(),
                          "links": [{"uri": x['uri'], "rect": list(x['from'])}
                                    for x in page.get_links() if x.get("uri")],
                          "width": page.rect.width, "height": page.rect.height})
        data = {"filename": path.name, "metadata": doc.metadata,
                "toc": doc.get_toc(), "pages": pages}
        save_json(OUT / f"{alias}.json", data)
        (OUT / f"{alias}.txt").write_text("\n\n".join(
            f"===== PDF PAGE {p['pdf_page']} =====\n{p['text']}" for p in pages), encoding="utf-8")
        inventory.append({"id": alias, "file": path.name, "bytes": path.stat().st_size,
                          "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                          "pages": len(pages), "text_chars": sum(len(p['text']) for p in pages),
                          "low_text_pages": [p['pdf_page'] for p in pages if len(p['text'].strip()) < 50],
                          "metadata": doc.metadata})

    path = next(ROOT.glob("*.xlsx"))
    with zipfile.ZipFile(path) as z:
        strings = []
        if "xl/sharedStrings.xml" in z.namelist():
            for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall("s:si", NS):
                strings.append("".join(t.text or "" for t in si.iterfind(".//s:t", NS)))
        wb = ET.fromstring(z.read("xl/workbook.xml"))
        rels = {e.attrib['Id']: e.attrib['Target'] for e in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        sheets = []
        for sheet in wb.findall("s:sheets/s:sheet", NS):
            rel_id = sheet.attrib['{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id']
            target = rels[rel_id]
            target = target.lstrip('/') if target.startswith('/') else 'xl/' + target
            xml = ET.fromstring(z.read(target))
            cells = []
            for c in xml.findall("s:sheetData/s:row/s:c", NS):
                v, f = c.find("s:v", NS), c.find("s:f", NS)
                typ = c.get('t', 'n')
                value = v.text if v is not None else None
                if typ == 's' and value is not None:
                    value = strings[int(value)]
                elif typ == 'inlineStr':
                    value = ''.join(t.text or '' for t in c.iterfind('.//s:t', NS))
                if value is None and f is None:
                    continue
                cell = {"cell": c.attrib['r'], "type": typ, "value": value}
                if f is not None:
                    cell['formula'] = f.text or ''
                    if f.attrib:
                        cell['formula_attributes'] = f.attrib
                cells.append(cell)
            name = sheet.attrib['name']
            slug = re.sub(r'[^a-zA-Z0-9]+', '_', name).strip('_').lower()
            validations = [{"attributes": dv.attrib,
                            "formula1": dv.findtext('s:formula1', default='', namespaces=NS),
                            "formula2": dv.findtext('s:formula2', default='', namespaces=NS)}
                           for dv in xml.findall('s:dataValidations/s:dataValidation', NS)]
            data = {"sheet": name, "state": sheet.get('state'), "cells": cells,
                    "validations": validations,
                    "merged_cells": [e.get('ref') for e in xml.findall('s:mergeCells/s:mergeCell', NS)]}
            save_json(OUT / f"xlsx_{slug}.json", data)
            (OUT / f"xlsx_{slug}.txt").write_text('\n'.join(
                f"{c['cell']}\t{json.dumps(c['value'], ensure_ascii=False)}" +
                (f"\tFORMULA: {c['formula']}" if 'formula' in c else '') for c in cells), encoding='utf-8')
            sheets.append({"sheet": name, "slug": slug, "state": sheet.get('state'),
                           "cells": len(cells), "formulas": sum('formula' in c for c in cells),
                           "errors": [c for c in cells if c['type'] == 'e'],
                           "validations": len(validations)})
        names = [{"name": n.get('name'), "reference": n.text} for n in wb.findall('s:definedNames/s:definedName', NS)]
        save_json(OUT / 'xlsx_meta.json', {"sheets": sheets, "defined_names": names,
                                          "core_properties": z.read('docProps/core.xml').decode() if 'docProps/core.xml' in z.namelist() else None})
        inventory.append({"id": "xlsx", "file": path.name, "bytes": path.stat().st_size,
                          "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "sheets": sheets})
    save_json(OUT / 'inventario.json', inventory)
    print(json.dumps(inventory, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    main()
