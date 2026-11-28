"""Linha de comando: criar fichas, atualizar pela semente e organizar sessões."""
import contextlib
import io
import json
import tempfile
import unittest
from pathlib import Path

from criador import cli
from criador.server import Store

BASE = {'level': 11, 'class': 'Elite', 'rank': 'A', 'role': 'Controller', 'clan': 'Non_Clan',
        'faction': 'Factionless', 'element': 'Terra', 'complexity': 2, 'players': 4, 'jutsuStyle': 'Auto'}


class CLITests(unittest.TestCase):
    def run_cli(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cli.main(['--dados', str(self.data), *args])
        return code, out.getvalue()

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.data = Path(self.tmp.name) / 'db'
        self.spec = Path(self.tmp.name) / 'npc.json'
        self.spec.write_text(json.dumps({'npcs': [
            {'name': 'Auto', 'seed': 'CLI-AUTO', 'config': BASE, 'title': 'Teste', 'tactics': 'Conversa.'},
            {'name': 'Manual', 'seed': 'CLI-MANUAL', 'config': BASE, 'jutsus': ['jiraya-0266', 'jiraya-0254']},
        ]}), encoding='utf-8')

    def tearDown(self):
        self.tmp.cleanup()

    def test_create_save_update_and_session(self):
        out_file = Path(self.tmp.name) / 'out.json'
        code, text = self.run_cli('criar', str(self.spec), '--saida', str(out_file), '--salvar',
                                  '--sessao', 'Sessão 09', '--uso', 'vai', '--criar-sessao')
        self.assertEqual(code, 0)
        exported = json.loads(out_file.read_text(encoding='utf-8'))['npcs']
        self.assertEqual([n['combat'] for n in exported], [{}, {}])
        manual = next(n for n in exported if n['seed'] == 'CLI-MANUAL')
        self.assertEqual([a['catalogId'] for a in manual['actions'] if a.get('sourceKind') == 'book'], ['jiraya-0266', 'jiraya-0254'])
        self.assertEqual(next(n for n in exported if n['seed'] == 'CLI-AUTO')['title'], 'Teste')
        # Running again updates the same sheets and the session entry instead of duplicating.
        self.run_cli('criar', str(self.spec), '--salvar', '--sessao', '9', '--uso', 'pode')
        store = Store(self.data)
        self.assertEqual(len(store.all()), 2)
        sessions = store.all_sessions()
        self.assertEqual(len(sessions), 1)
        self.assertEqual({e['use'] for e in sessions[0]['entries']}, {'pode'})
        self.assertEqual(len(sessions[0]['entries']), 2)
        code, _ = self.run_cli('sessao', 'Sessão 09', '--semente', 'CLI-AUTO', '--uso', 'vai', '--nota', 'Cena 1')
        entry = next(e for e in Store(self.data).all_sessions()[0]['entries'] if e['seed'] == 'CLI-AUTO')
        self.assertEqual((entry['use'], entry['note']), ('vai', 'Cena 1'))

    def test_rejects_out_of_profile_jutsus_and_unknown_session(self):
        self.spec.write_text(json.dumps({'name': 'Fogo', 'config': BASE, 'jutsus': ['jiraya-0360']}), encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'natureza Fogo'):
            self.run_cli('criar', str(self.spec))
        self.assertEqual(self.run_cli('criar', str(self.spec), '--permitir-avisos')[0], 0)
        with self.assertRaisesRegex(ValueError, 'Sessão não encontrada'):
            self.run_cli('criar', str(self.spec), '--permitir-avisos', '--salvar', '--sessao', 'Inexistente')


if __name__ == '__main__': unittest.main(verbosity=2)
