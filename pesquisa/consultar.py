"""Consulta páginas e intervalos das evidências extraídas, em UTF-8."""
import argparse
import json
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent / 'fontes'


def colnum(s):
    n = 0
    for c in s:
        n = n * 26 + ord(c) - 64
    return n


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    p = argparse.ArgumentParser()
    p.add_argument('source')
    p.add_argument('range', nargs='?', default='1-9999')
    p.add_argument('--formulas', action='store_true')
    args = p.parse_args()
    data = json.loads((BASE / (args.source + '.json')).read_text(encoding='utf-8'))
    if 'pages' in data:
        a, b = map(int, (args.range if '-' in args.range else args.range+'-'+args.range).split('-'))
        for page in data['pages'][a-1:b]:
            print(f"\n===== {args.source.upper()} PDF {page['pdf_page']} =====\n{page['text']}")
    else:
        a, b = (args.range if ':' in args.range else args.range+':'+args.range).split(':')
        ca, ra = re.fullmatch(r'([A-Z]+)(\d+)', a).groups()
        cb, rb = re.fullmatch(r'([A-Z]+)(\d+)', b).groups()
        for cell in data['cells']:
            cc, rr = re.fullmatch(r'([A-Z]+)(\d+)', cell['cell']).groups()
            if int(ra) <= int(rr) <= int(rb) and colnum(ca) <= colnum(cc) <= colnum(cb):
                print(cell['cell'], json.dumps(cell['value'], ensure_ascii=False),
                      ('FORMULA: '+cell.get('formula','')) if args.formulas else '')


if __name__ == '__main__':
    main()
