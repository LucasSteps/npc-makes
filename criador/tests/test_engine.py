"""Contratos mecânicos, limites de entrada e persistência. Só biblioteca padrão."""
import copy
import json
import math
import random
import tempfile
import unittest
from decimal import Decimal, ROUND_FLOOR
from pathlib import Path
from criador import engine as e
from criador.server import Store, validate_npc


def build(**config):
    return e.generate({'seed':'REGRESSAO-MESA-1', 'config':config})


class EngineTests(unittest.TestCase):
    def test_golden_elite_defender(self):
        n=build(level=12, rank='B', **{'class':'Elite'}, role='Defender', clan='Nara', armor='Pesada')
        s=n['stats']
        self.assertEqual(s['attributes'],dict(con=6,str=4,dex=2,wis=1,int=1,cha=0))
        self.assertEqual((s['hp'],s['cp'],s['ac'],s['dr'],s['pb'],s['initiative'],s['tenacity']), (344,301,21,7,6,7,6))
        self.assertEqual(n['actions'][0]['attacks'],4)
        self.assertEqual(n['actions'][0]['damage'],'2d8+1')
        self.assertEqual(s['gates'],[]) # Phases default to Solo; Elite is optional/manual.

    def test_golden_solo_and_players(self):
        n=build(level=12,rank='B',**{'class':'Solo'},players=4,clan='Nara',armor='Média')
        s=n['stats']
        self.assertEqual((s['hp'],s['cp'],s['ac'],s['tenacity'],s['eliteActions']), (382,382,22,12,3))
        self.assertEqual(s['gates'],[229,114])
        more=build(level=12,rank='B',**{'class':'Solo'},players=6,clan='Nara',armor='Média')
        self.assertEqual(more['stats']['hp']-s['hp'],72)
        self.assertEqual(more['stats']['eliteActions'],5)

    def test_minion_contract(self):
        for level in range(1,31):
            n=build(level=level,**{'class':'Minion'})
            self.assertEqual(n['stats']['hp'],10+level)
            self.assertEqual(n['stats']['cp'],0)
            self.assertTrue(n['stats']['autoFailSaves'])
            self.assertEqual(n['actions'][0]['attacks'],1)
            self.assertEqual(n['actions'][1]['cost'],0)
            self.assertIn(n['actions'][1]['rank'],['D','C'])
            self.assertEqual(n['traits'],[])

    def test_generation_matrix(self):
        # 1,398 configurations: all valid levels, classes, functions and armor types.
        count=0
        for cls in e.CLASSES:
            for level in range({'Elite':3,'Solo':5}.get(cls,1),31):
                for role in (['Controller'] if cls=='Solo' else e.ROLES):
                    for armor in ['Leve','Média','Pesada']:
                        n=build(level=level,role=role,armor=armor,**{'class':cls})
                        self.assertGreater(n['stats']['hp'],0)
                        self.assertGreaterEqual(n['stats']['cp'],0)
                        for a in n['actions']:
                            if a.get('damage'):
                                self.assertRegex(a['damage'],r'^\d+d\d+(?:\+\d+)?$')
                            if a.get('rank'):
                                self.assertLessEqual(e.jutsus.RANKS.index(a['rank']),e.jutsus.RANKS.index(n['config']['rank']))
                        for t in n['traits']:
                            self.assertTrue(cls=='Solo' or t['role']==role)
                            # Traits share the jutsu ceiling (level, class and NPC rank).
                            self.assertLessEqual(e.RANKS.index(t['rank']),e.highest_rank(n['config']))
                        count+=1
        self.assertEqual(count,1398)

    def test_traits_fill_from_rank_ceiling(self):
        # Rule revised on 18/10/2026: most traits at the ceiling, never two ranks below when a closer option exists.
        for cls,level,top in [('Standard',9,'B'),('Elite',11,'A'),('Solo',15,'S'),('Solo',20,'S')]:
            for role in (['Controller'] if cls=='Solo' else e.ROLES):
                for complexity in (1,2,3):
                    with self.subTest(cls=cls,level=level,role=role,complexity=complexity):
                        total=at_top=0
                        for seed in range(10):
                            n=e.generate({'seed':f'TETO-{seed}','config':{'class':cls,'level':level,'rank':'S','role':role,'complexity':complexity}})
                            c=n['config'];ceiling=e.highest_rank(c)
                            self.assertEqual(e.RANKS[ceiling],top)
                            ids=set(e.CURATED)-(e.SAVE_JUTSU_TRAITS if c['role'] in ('Striker','Lurker','Solo') and complexity==1 else set())
                            pool=[t for t in e.PACK_TRAITS if e.trait_number(t) in ids and (cls=='Solo' or t['role']==c['role'])]
                            free=lambda r:sum(1 for t in pool if t['rank']==e.RANKS[r] and e.trait_number(t) not in e.TRAIT_REQUIRES)
                            ranks=[e.RANKS.index(t['rank']) for t in n['traits']]
                            self.assertEqual(len(ranks),complexity+(cls!='Standard'))
                            self.assertEqual(len({t['id'] for t in n['traits']}),len(ranks))
                            self.assertTrue(all(r<=ceiling for r in ranks))
                            self.assertGreaterEqual(ranks.count(ceiling),min(len(ranks),free(ceiling)))
                            if free(ceiling)+free(ceiling-1)>=len(ranks):
                                self.assertTrue(all(r>=ceiling-1 for r in ranks),ranks)
                            for t in n['traits']:
                                needs=e.TRAIT_REQUIRES.get(e.trait_number(t))
                                if needs:self.assertTrue(needs&{e.trait_number(x) for x in n['traits']})
                            total+=len(ranks);at_top+=ranks.count(ceiling)
                        self.assertGreater(at_top*2,total)
        # Determinism by seed is preserved.
        config={'class':'Elite','level':11,'rank':'A','role':'Lurker','complexity':3}
        self.assertEqual(e.generate({'seed':'X','config':config})['traits'],e.generate({'seed':'X','config':config})['traits'])

    def test_trait_exclusions_and_prerequisites(self):
        rng=__import__('random').Random(7)
        for _ in range(300):
            c=e.normalize({'class':rng.choice(['Standard','Elite','Solo']),'level':rng.randint(15,30),'rank':'S',
                           'role':rng.choice(e.ROLES),'complexity':rng.randint(1,3)},rng)
            numbers={e.trait_number(t) for t in e.choose_traits(c,rng)}
            if c['role'] in ('Striker','Lurker','Solo') and c['complexity']==1:
                self.assertFalse(numbers&e.SAVE_JUTSU_TRAITS)
            for trait,needs in e.TRAIT_REQUIRES.items():
                if trait in numbers:self.assertTrue(numbers&needs)
        self.assertNotIn(142,e.CURATED) # Combat Conductor: source text is missing its key verb.

    def test_strike_boundaries(self):
        for cls in ['Standard','Elite','Solo']:
            for level,standard,elite in [(5,1,2),(6,2,3),(10,2,3),(11,3,4),(30,3,4)]:
                n=build(level=level,**{'class':cls})
                self.assertEqual(n['actions'][0]['attacks'],standard if cls=='Standard' else elite)
                self.assertNotIn('x',n['actions'][0]['damage'])

    def test_area_lookup_and_no_underflow(self):
        n=build(level=8,rank='C',complexity=2,jutsuSource='freeform')
        area=next(a for a in n['actions'] if a['id']=='area')
        self.assertEqual(area['damage'],e.pool(7,'C','Standard')['dice'])
        self.assertFalse(any(a['id']=='area' for a in build(level=1)['actions']))
        with self.assertRaises(ValueError):e.pool(0,'D','Standard')
        with self.assertRaises(ValueError):e.pool(31,'D','Standard')

    def test_rank_unlocks(self):
        for cls,threshold in [('Standard',5),('Elite',3),('Solo',5)]:
            n=build(level=threshold,rank='S',jutsuSource='freeform',**{'class':cls})
            self.assertEqual(n['actions'][1]['rank'],'C')
        self.assertEqual(build(level=30,rank='D',jutsuSource='freeform')['actions'][1]['rank'],'D')

    def test_iconic_manual_base_not_compounded(self):
        n=build(level=8,iconic=True,role='Controller',attributes=dict.fromkeys(e.ATTRS,2))
        self.assertEqual(n['stats']['attributes']['int'],3)
        self.assertEqual(n['stats']['attacks']['Ninjutsu']['attack'],9)
        for _ in range(3):n=e.recalculate(n)
        self.assertEqual(n['stats']['attributes']['int'],3)

    def test_exact_reserves(self):
        for level in range(1,31):
            n=build(level=level,rank='B',role='Striker',clan='Non_Clan')
            con=n['stats']['attributes']['con']
            exact=Decimal(10+con*level)+Decimal(6*level)*Decimal('2.3')
            self.assertEqual(n['stats']['hp'],max(1,int(exact.to_integral_value(rounding=ROUND_FLOOR))))

    def test_clan_bonuses(self):
        a=build(level=8,rank='C',clan='Non_Clan');u=build(level=8,rank='C',clan='Uzumaki');s=build(level=8,rank='C',clan='Senju')
        self.assertEqual(u['stats']['hp'],a['stats']['hp'])
        self.assertEqual(u['stats']['cp']-a['stats']['cp'],20)
        self.assertEqual(s['stats']['hp']-a['stats']['hp'],20)

    def test_seed_and_resolved_configuration(self):
        payload={'seed':'A MESMA MISSÃO','config':{'clan':'Aleatório','role':'Aleatório','faction':'Aleatória'},'randomize':True}
        n=e.generate(payload)
        self.assertEqual(n,e.generate(payload))
        reproduced=e.generate({'seed':n['seed'],'config':n['config']})
        self.assertEqual(n,reproduced)
        self.assertNotEqual(build()['seed'],e.generate({})['seed'])

    def test_random_locks_and_levels(self):
        for seed in range(100):
            n=e.generate({'seed':str(seed),'randomize':True,'locks':['level','class','name'],
                          'config':{'level':8,'class':'Elite','name':'Nome preservado'}})
            self.assertEqual((n['config']['level'],n['config']['class'],n['name']),(8,'Elite','Nome preservado'))
        n=e.generate({'seed':'solo','randomize':True,'locks':['class'],'config':{'class':'Solo'}})
        self.assertGreaterEqual(n['config']['level'],5)

    def test_recalculation_preserves_manual_work(self):
        n=build();n['secret']='O segredo editado';n['notes']='Um encontro anterior.'
        n['actions'].append({'id':'custom','name':'Meu jutsu','description':'Efeito','review':'manual'})
        n['combat']['hp']=1
        n['config']['level']=12
        updated=e.recalculate(n)
        self.assertEqual(updated['secret'],n['secret'])
        self.assertEqual(updated['notes'],n['notes'])
        self.assertEqual(updated['actions'][-1]['id'],'custom')
        self.assertEqual(updated['combat']['hp'],updated['stats']['hp'])

    def test_tenacity_and_ally_budget(self):
        self.assertEqual(build(level=9,**{'class':'Elite'})['stats']['tenacity'],5)
        n=build(level=12,**{'class':'Elite'},players=6)
        self.assertEqual(n['stats']['sharedEliteActions'],2)
        for attitude in ['Aliado','Neutro']:
            n=build(level=12,**{'class':'Solo'},attitude=attitude)
            self.assertEqual(n['stats']['eliteActions'],0)

    def test_narrative_only(self):
        n=build(kind='story')
        self.assertTrue(n['hook'])
        self.assertEqual(n['actions'],[])
        self.assertEqual(n['traits'],[])

    def test_invalid_configuration(self):
        for conf in [dict(level=0),dict(level=31),dict(level=1.5),dict(level=float('nan')),dict(players=0),dict(players=11),
                     dict(rank='E'),dict(clan='Inventado'),dict(armor='Nada'),dict(role='Solo'),dict(complexity=4),
                     {'class':'Solo','level':4},{'class':'Elite','level':2}]:
            with self.subTest(conf=conf),self.assertRaises(ValueError):build(**conf)

    def test_catalogue_counts_filters_and_identity(self):
        self.assertEqual(e.catalogue('jutsu')['total'],1413)
        self.assertEqual(e.catalogue('trait')['total'],150)
        self.assertEqual(e.catalogue('legacy')['total'],899)
        self.assertEqual(e.catalogue('trait',group='Defender')['total'],30)
        self.assertGreater(e.catalogue('legacy',group='Clan')['total'],0)
        self.assertEqual(e.catalogue('trait',query='aura'),e.catalogue('trait',query='AÚRA'))
        self.assertEqual(len({x['id'] for x in e.JUTSUS}),1413)
        self.assertEqual(e.catalogue('jutsu',query='não existe isto xyz')['total'],0)

    def test_dice_parser(self):
        for _ in range(20):
            self.assertIn(e.roll('1d20+6')['total'],range(7,27))
            self.assertIn(e.roll('2d6-3')['total'],range(-1,10))
        for exp in ['__import__("os")','1d1','101d6','1d1001','1d6;2d6','1d6**2','1d6+','NaN','100d6+1d6','1d20+999999']:
            with self.subTest(exp=exp),self.assertRaises(ValueError):e.roll(exp)


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.store=Store(self.tmp.name)

    def tearDown(self):self.tmp.cleanup()

    def test_crud_and_reopen(self):
        n=self.store.save(build())
        self.assertTrue(n['id']);self.assertTrue(n['createdAt'])
        n['name']='Nome revisado'
        n=self.store.save(n)
        reopened=Store(self.tmp.name)
        self.assertEqual(reopened.get(n['id'])['name'],'Nome revisado')
        self.assertEqual(len(reopened.all()),1)
        self.assertTrue(reopened.delete(n['id']))
        self.assertIsNone(reopened.get(n['id']))

    def test_backup_import_as_copies(self):
        n=self.store.save(build())
        self.assertEqual(self.store.import_data({'npcs':[n,n]}),2)
        self.assertEqual(len(self.store.all()),3)
        self.assertEqual(len({n['id'] for n in self.store.all()}),3)

    def test_atomic_validation(self):
        valid=build();invalid=build();invalid['schemaVersion']=99
        with self.assertRaises(ValueError):self.store.import_data({'npcs':[valid,invalid]})
        self.assertEqual(self.store.all(),[])

    def test_derived_stats_not_trusted(self):
        n=build();hp=n['stats']['hp'];n['stats']['hp']=999999
        self.assertEqual(self.store.save(n)['stats']['hp'],hp)

    def test_bad_import_shape(self):
        for field,value in [('combat',[]),('actions',[{'name':{}}]),('name',''),('profile','outro')]:
            n=build();n[field]=value
            with self.subTest(field=field),self.assertRaises(ValueError):validate_npc(n)
        n=build();n['actions'][0]['attack']='<img src=x onerror=alert(1)>'
        with self.assertRaises(ValueError):validate_npc(n)


if __name__=='__main__':unittest.main(verbosity=2)
