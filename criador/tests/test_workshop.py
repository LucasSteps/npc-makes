"""Regressões de preservação, lotes e composição manual."""
from copy import deepcopy
import tempfile
import unittest
from criador import engine, encounters, workshop
from criador.server import Store, validate_encounter


class WorkshopTests(unittest.TestCase):
    def npc(self):
        n=engine.generate({'config':{'level':8,'class':'Elite','players':4},'seed':'BASE'})
        n.update(notes='Não apagar',tactics='Tática escrita pelo mestre',retreat='Recuar pelo rio',campaign='Fronteira',tags='rival, ponte')
        n['combat']['hp']=7;n['combat']['cp']=2
        return n

    def encounter(self):
        return encounters.generate({'config':{'party':[{'name':str(i),'level':8} for i in range(4)],'difficulty':'moderate','composition':'squad','enemyCount':3},'seed':'ENCONTRO'})

    def test_identity_isolated_from_mechanics_and_notes(self):
        original=self.npc();before=deepcopy(original)
        for section in ('name','story','all','tactics'):
            result=workshop.identity({'npc':original,'section':section,'seed':'NOVA-HISTORIA'})
            for key in ('stats','actions','traits','combat','notes','campaign','tags','seed'):
                self.assertEqual(result[key],before[key],key)
            config=deepcopy(result['config']);config['name']=before['config']['name']
            self.assertEqual(config,before['config'])
        self.assertEqual(original,before)

    def test_identity_sections_and_determinism(self):
        original=self.npc();payload={'npc':original,'section':'name','seed':'IDENTIDADE'}
        result=workshop.identity(payload)
        self.assertEqual(result,workshop.identity(payload))
        for key in ('secret','appearance','voice','tactics','retreat'):self.assertEqual(result[key],original[key])
        self.assertEqual(result['identitySeed'],'IDENTIDADE')

    def test_batch_reproducible_and_unique(self):
        p={'count':12,'seed':'LOTE','config':{'level':8,'class':'Standard','name':'Sentinela'},'varyRoles':True}
        a=workshop.batch(p);b=workshop.batch(p)
        self.assertEqual(a,b);self.assertEqual(len(a['npcs']),12)
        self.assertEqual(len({n['name'] for n in a['npcs']}),12)
        self.assertEqual(len({n['config']['role'] for n in a['npcs']}),5)
        for n in a['npcs']:self.assertEqual(n['stats'],engine.stats(n['config']))

    def test_batch_solo_and_limits(self):
        a=workshop.batch({'count':3,'config':{'level':8,'class':'Solo'},'varyRoles':True})
        self.assertTrue(all(n['config']['role']=='Solo' for n in a['npcs']))
        for value in (0,13,1.5,'bad'):
            with self.assertRaises(ValueError):workshop.batch({'count':value})

    def test_recalculate_preserves_authored_tactics_and_custom_resource(self):
        n=self.npc();n['actions'][0].update(name='Strike ajustado',description='2d8 customizado',damage='2d8',review='manual')
        n['traits'][0].update(description='Traço personalizado',review='manual')
        n['config']['level']=9
        result=engine.recalculate(n)
        for key in ('notes','campaign','tags','tactics','retreat'):self.assertEqual(result[key],n[key])
        strikes=[a for a in result['actions'] if a['id']=='strike']
        self.assertEqual(len(strikes),1);self.assertEqual(strikes[0]['damage'],'2d8')
        self.assertEqual(len([t for t in result['traits'] if t['id']==n['traits'][0]['id']]),1)
        self.assertEqual(result['combat']['hp'],result['stats']['hp'])

    def test_duplicate_is_independent_and_budget_updates(self):
        n=self.encounter();original=deepcopy(n)
        result=validate_encounter(encounters.revise({'encounter':n,'op':'duplicate','index':0}))
        self.assertEqual(n,original);self.assertEqual(len(result['npcs']),4)
        self.assertEqual(len({p['name'] for p in result['npcs']}),4)
        result['npcs'][0]['combat']['hp']=0
        self.assertNotEqual(result['npcs'][1]['combat']['hp'],0)
        self.assertGreater(result['analysis']['rel'],n['analysis']['rel'])

    def test_import_recalculate_players_and_replacement_count(self):
        npc=self.npc();npc['config']['players']=8;n=self.encounter()
        result=validate_encounter(encounters.revise({'encounter':n,'op':'import','npc':npc}))
        self.assertEqual(len(result['npcs']),4)
        new=result['npcs'][-1];self.assertEqual(new['config']['players'],4)
        self.assertEqual(new['combat']['hp'],new['stats']['hp']);self.assertEqual(new['tactics'],npc['tactics'])
        result=validate_encounter(encounters.revise({'encounter':n,'op':'replace','index':1,'npc':npc}))
        self.assertEqual(len(result['npcs']),3);self.assertEqual(result['npcs'][1]['name'],npc['name'])

    def test_bulk_level_change_and_atomic_failure(self):
        n=self.encounter();original=deepcopy(n)
        result=validate_encounter(encounters.revise({'encounter':n,'op':'levels','delta':1}))
        for old,new in zip(n['npcs'],result['npcs']):self.assertEqual(new['config']['level'],old['config']['level']+1)
        n['npcs'][-1]['config']['level']=30
        before=deepcopy(n)
        with self.assertRaises(ValueError):encounters.revise({'encounter':n,'op':'levels','delta':1})
        self.assertEqual(n,before)
        self.assertNotEqual(original['analysis']['rel'],result['analysis']['rel'])

    def test_models_keep_random_choices_and_locks(self):
        m=workshop.validate_model({'entity':'model','kind':'npc','name':'Ofensivo','config':{'level':8,'class':'Standard','clan':'Aleatório','role':'Aleatório'},'locks':['level']})
        self.assertEqual(m['config']['clan'],'Aleatório');self.assertEqual(m['locks'],['level'])

    def test_models_backup_and_import_are_transactional(self):
        with tempfile.TemporaryDirectory() as temp:
            store=Store(temp)
            m=store.save_model({'entity':'model','kind':'npc','name':'Modelo','config':{'level':8}})
            self.assertEqual(Store(temp).all_models()[0]['id'],m['id'])
            self.assertEqual(store.import_bundle({'models':[m]}),{'count':0,'encounters':0,'models':1})
            self.assertEqual(len(store.all_models()),2)
            bad=deepcopy(m);bad['config']['level']=999
            with self.assertRaises(ValueError):store.import_bundle({'npcs':[self.npc()],'models':[bad]})
            self.assertEqual(store.all(),[]);self.assertEqual(len(store.all_models()),2)
            self.assertTrue(store.delete_model(m['id']));self.assertEqual(len(store.all_models()),1)


if __name__=='__main__':unittest.main()
