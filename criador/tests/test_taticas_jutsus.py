"""Tactical coverage, sustainable attacks and rank ceiling in generated kits."""
from collections import Counter
import random
import unittest

from criador import engine as e, jutsus as j, taticas_jutsus as tactics


def config(**values):
    return e.normalize(dict(level=20,role='Controller',**values),random.Random(0))


def entry(role, rank, suffix='', **metadata):
    return {'id':f'{role}-{rank}-{suffix}', 'rank':rank, 'custo_numerico':{'E':1,'D':5,'C':9,'B':14,'A':20,'S':25}[rank],
            'tactical':dict(roles=[role],activation='action',concentration=False,
                            routineAttack=role=='attack',reliableDefense=role=='defense',**metadata)}


def rich_pool():
    return [entry(role,rank,str(i)) for role in tactics.ROLE_LABELS for rank in tactics.RANKS for i in range(3)]


def assemble(pool, count=5, seed=0, c=None, cp=200):
    return tactics.assemble(c or config(),{'cp':cp},random.Random(seed),pool,'S',lambda x:1,count)


class TacticalKitTests(unittest.TestCase):
    def test_core_roles_use_the_ceiling_without_catalogue_bias(self):
        pool=rich_pool()+[entry('attack','D',f'extra-{i}') for i in range(500)]
        for seed in range(30):
            kit,report=assemble(pool,seed=seed)
            # Controller: attack, defense, control, control at S; mobility one rank below.
            self.assertEqual(Counter(x['rank'] for x in kit),Counter({'S':4,'A':1}))
            self.assertTrue(all(slot['met'] for slot in report['slots']))
            self.assertEqual(report['warnings'],[])
            for slot,x in zip(report['slots'],kit):
                self.assertEqual(x['rank'],'A' if slot['role'] in tactics.SUPPORTING_ROLES else 'S')

    def test_counts_determinism_and_unique_techniques(self):
        for count in (1,2,3,5,7,12):
            with self.subTest(count=count):
                first=assemble(rich_pool(),count=count)
                self.assertEqual(first,assemble(rich_pool(),count=count))
                kit,report=first
                self.assertEqual(len(kit),count)
                self.assertEqual(len({x['id'] for x in kit}),count)
                self.assertGreater(sum(x['rank']=='S' for x in kit),count/2)
                self.assertTrue(all(x['rank'] in 'AS' for x in kit))
                if count>1:
                    self.assertTrue(any('attack' in x['tactical']['roles'] for x in kit))
                    self.assertTrue(any('defense' in x['tactical']['roles'] for x in kit))

    def test_core_attack_budget_and_reaction_limits(self):
        pool=rich_pool()
        for x in pool:
            if x['id'].endswith('-1'):
                x['tactical']['activation']='reaction'
                x['tactical']['routineAttack']=False
            if x['id'].endswith('-2'):
                x['tactical']['concentration']=True
                x['tactical']['routineAttack']=False
        for seed in range(15):
            kit,report=assemble(pool,cp=30,seed=seed)
            self.assertTrue(kit[0]['tactical']['routineAttack'])
            self.assertLessEqual(2*kit[0]['custo_numerico']+kit[1]['custo_numerico'],30)
            self.assertLessEqual(sum(x['tactical']['activation']=='reaction' for x in kit),2)
            self.assertLessEqual(sum(x['tactical']['concentration'] for x in kit),2)

    def test_supporting_slot_never_two_ranks_below_when_related_function_exists(self):
        # Only D mobility exists; utility (a mobility fallback) offers an A option.
        pool=[x for x in rich_pool() if x['tactical']['roles'][0] not in ('mobility','utility')]
        pool+=[entry('mobility','D',str(i)) for i in range(3)]+[entry('utility','A','near')]
        for seed in range(10):
            kit,report=assemble(pool,seed=seed)
            mobility=next(i for i,slot in enumerate(report['slots']) if slot['role']=='mobility')
            self.assertGreaterEqual(tactics.RANKS.index(kit[mobility]['rank']),tactics.RANKS.index('A'))

    def test_missing_functions_are_reported_without_inventing_entries(self):
        pool=[entry('attack',rank) for rank in 'DCBAS']
        kit,report=assemble(pool)
        self.assertEqual(len(kit),5)
        self.assertFalse(report['slots'][1]['met'])
        self.assertTrue(any('Defesa:' in warning for warning in report['warnings']))
        self.assertTrue(all(x in pool for x in kit))
        kit,report=assemble([])
        self.assertEqual(kit,[])
        self.assertTrue(report['warnings'])

    def test_defense_does_not_consume_only_attack(self):
        attack=entry('attack','B')
        attack['tactical']['roles'].append('defense')
        attack['tactical']['reliableDefense']=True
        defense=entry('defense','S')
        kit,report=assemble([attack,defense],count=2)
        self.assertEqual(kit[0]['id'],attack['id'])
        self.assertEqual(kit[1]['id'],defense['id'])
        self.assertTrue(all(slot['met'] for slot in report['slots']))

    def test_supporter_prioritizes_real_healing_when_enabled(self):
        c=config()
        c.update(role='Supporter',jutsuMedical=True)
        kit,report=assemble(rich_pool(),c=c)
        self.assertEqual(report['slots'][2]['role'],'healing')
        self.assertIn('healing',kit[2]['tactical']['roles'])
        c['jutsuMedical']=False
        self.assertEqual(assemble(rich_pool(),c=c)[1]['slots'][2]['role'],'support')

    def test_source_tags_distinguish_defense_damage_and_prerequisites(self):
        by_name={x['nome']:x for x in j.CATALOG}
        for name in ('Substitution Technique','Chakra Shield','Brutal Block'):
            self.assertIn('defense',by_name[name]['tactical']['roles'])
        for name in ('Counter-Strike','Counter Shot','Medical Release: Twisted Healing','Effortless Paralysis'):
            self.assertNotIn('defense',by_name[name]['tactical']['roles'])
        self.assertNotIn('attack',by_name['Effortless Paralysis']['tactical']['roles'])
        self.assertFalse(by_name['Closing In']['tactical']['routineAttack'])
        self.assertIn('healing',by_name['Medical Release: Healing Elixir']['tactical']['roles'])
        self.assertNotIn('healing',by_name['Medical Release: Twisted Healing']['tactical']['roles'])
        self.assertNotIn('mobility',by_name['Misleading Duplicate']['tactical']['roles'])
        c=config(jutsuAdvanced=True)
        for name in ('Unpredictable Blows','Dreadnaught Guard'):
            self.assertTrue(any('postura' in reason for reason in j.reasons(by_name[name],c,e.stats(c),'S')))

    def test_negative_text_does_not_become_a_useful_effect(self):
        x={'nome':'Synthetic condition','descricao':'A target that takes damage can repeat its save. The target is immune to this jutsu on a success. The target speed is reduced by 10 feet.',
           'tempo_conjuracao':'1 Reaction, when you take damage.','duracao':'Instant'}
        p=tactics.profile(x)
        for role in ('attack','defense','mobility','healing'):
            self.assertNotIn(role,p['roles'])

    def test_real_kits_cover_attack_and_defense_with_filters(self):
        for style in j.STYLES:
            for level in (1,8,20):
                for seed in ('KIT-A','KIT-B'):
                    n=e.generate({'seed':seed,'config':{'level':level,'jutsuStyle':style,'jutsuWeapons':style=='Bukijutsu'}})
                    with self.subTest(style=style,level=level,seed=seed):
                        kit=[j.BY_ID[x['id']] for x in n['actions'][1:]]
                        self.assertTrue(any('attack' in x['tactical']['roles'] for x in kit))
                        self.assertTrue(any('defense' in x['tactical']['roles'] for x in kit))
                        self.assertTrue(all(not j.reasons(x,n['config'],n['stats'],n['jutsuSelection']['maxRank']) for x in kit))
