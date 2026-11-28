import tempfile
import unittest
from copy import deepcopy
from criador import encounters as e
from criador.server import Store, validate_encounter

def party(level=8,count=4):return [{'name':f'Jogador {i+1}','level':level} for i in range(count)]
def enemy(level,cls='Standard',mod=0):return {'name':'NPC','config':{'level':level,'class':cls},'encounterModTier':mod}
def generated(**kwargs):return e.generate({'seed':'ENCONTRO-TESTE','config':{'party':party(),**kwargs}})

class EncounterMathTests(unittest.TestCase):
    def test_reference_four_standards(self):
        a=e.analyze(party(),[enemy(8)]*4)
        self.assertEqual((a['pal'],a['tel'],a['rel'],a['difficulty']),(8,32,8,'moderate'))
    def test_class_weights(self):
        for cls,weight in [('Minion',.5),('Standard',1),('Elite',2),('Solo',4)]:
            a=e.analyze(party(),[enemy(8,cls)])
            self.assertEqual(a['tel'],8*weight)
            self.assertEqual(a['rel'],2*weight)
    def test_extra_enemy_multiplier_steps(self):
        for count,mult in [(4,1),(5,1),(6,1.5),(7,1.5),(8,2)]:
            a=e.analyze(party(),[enemy(8)]*count)
            self.assertEqual(a['quantityMultiplier'],mult)
            self.assertEqual(a['rel'],count*8*mult/4)
    def test_four_level_adjustment_and_mod_order(self):
        a=e.analyze(party(),[enemy(12),enemy(4)])
        self.assertEqual([r['levelFactor'] for r in a['rows']],[2,.5])
        self.assertEqual(a['adjustedTel'],26)
        a=e.analyze(party(),[enemy(10,'Elite',1)])
        self.assertEqual((a['tel'],a['adjustedTel'],a['rel']),(24,48,12))
    def test_fractional_thresholds_are_exact(self):
        self.assertEqual(e.rounded_difference(5,2),3)
        self.assertEqual(e.rounded_difference(-5,2),-3)
        self.assertEqual(e.rounded_difference(2499,1000),2)
        self.assertEqual(e.rounded_difference(-1499,1000),-1)
        a=e.analyze([{'level':7},{'level':10},{'level':4},{'level':8}],[enemy(8)]*4)
        self.assertEqual(a['pal'],7.25)
    def test_generation_reproducible_and_valid(self):
        n=generated(difficulty='hard')
        self.assertEqual(n,generated(difficulty='hard'))
        self.assertTrue(n['analysis']['matched'])
        validate_encounter(n)
        self.assertTrue(all(x['config']['players']==4 for x in n['npcs']))
    def test_difficulty_modes(self):
        for mode in e.COMPOSITIONS:
            for difficulty in e.DIFFICULTIES:
                with self.subTest(mode=mode,difficulty=difficulty):
                    n=generated(composition=mode,difficulty=difficulty)
                    self.assertTrue(n['analysis']['matched'])
                    if mode=='boss':self.assertEqual(n['npcs'][0]['config']['class'],'Solo')
                    if mode=='horde':self.assertTrue(all(x['config']['class']=='Minion' for x in n['npcs']))
    def test_all_party_sizes_and_level_extremes(self):
        for count in range(1,11):
            for level in [1,5,15,30]:
                n=generated(party=party(level,count))
                self.assertEqual(n['analysis']['players'],count)
                self.assertTrue(all(x['config']['players']==count for x in n['npcs']))
                self.assertTrue(all(1<=x['config']['level']<=30 for x in n['npcs']))
    def test_fixed_count_and_unreachable_difficulty(self):
        n=generated(enemyCount=7)
        self.assertEqual(len(n['npcs']),7)
        n=generated(party=party(1,1),composition='boss',difficulty='easy')
        self.assertFalse(n['analysis']['matched'])
        self.assertEqual(n['analysis']['difficulty'],'deadly')
        self.assertGreaterEqual(n['npcs'][0]['config']['level'],5)
        self.assertTrue(n['analysis']['warnings'])
    def test_roster_edits_recalculate_budget(self):
        n=generated(composition='squad',enemyCount=4)
        original=n['npcs'][0]['name']
        n=e.revise({'encounter':n,'op':'update','index':0,'changes':{'level':12,'class':'Elite','modTier':1}})
        self.assertEqual(n['npcs'][0]['name'],original)
        self.assertEqual(n['analysis']['rows'][0]['budgetLevel'],14)
        self.assertEqual(n['npcs'][0]['combat']['hp'],n['npcs'][0]['stats']['hp'])
        n=e.revise({'encounter':n,'op':'remove','index':0})
        self.assertEqual(n['analysis']['enemyCount'],3)
        n=e.revise({'encounter':n,'op':'add'})
        self.assertEqual(n['analysis']['enemyCount'],4)
    def test_invalid_inputs(self):
        for change in [{'party':[]},{'party':party(count=11)},{'party':[{'level':0}]},{'difficulty':'unknown'},{'enemyCount':25},{'enemyCount':1.5},{'complexity':0}]:
            with self.subTest(change=change),self.assertRaises(ValueError):generated(**change)
    def test_horde_names_remain_distinct(self):
        n=generated(enemyCount=24,composition='horde',clan='Uchiha')
        self.assertEqual(len({x['name'] for x in n['npcs']}),24)

class EncounterStoreTests(unittest.TestCase):
    def test_save_import_and_delete(self):
        with tempfile.TemporaryDirectory() as directory:
            store=Store(directory);n=generated();saved=store.save_encounter(n)
            saved['notes']='Rota alternativa pela montanha.';store.save_encounter(saved)
            reopened=Store(directory)
            self.assertEqual(reopened.all_encounters()[0]['notes'],saved['notes'])
            result=store.import_bundle({'npcs':[],'encounters':[saved]})
            self.assertEqual(result,{'count':0,'encounters':1})
            self.assertEqual(len(store.all_encounters()),2)
            self.assertTrue(store.delete_encounter(saved['id']))
    def test_atomic_backup_and_analysis_recalculation(self):
        with tempfile.TemporaryDirectory() as directory:
            store=Store(directory);n=generated();n['analysis']['difficulty']='deadly'
            saved=store.save_encounter(n)
            self.assertEqual(saved['analysis']['difficulty'],'moderate')
            invalid=deepcopy(n);invalid['npcs'][0]['config']['players']=7
            with self.assertRaises(ValueError):store.import_bundle({'npcs':[n['npcs'][0]],'encounters':[invalid]})
            self.assertEqual(store.all(),[])

if __name__=='__main__':unittest.main(verbosity=2)
