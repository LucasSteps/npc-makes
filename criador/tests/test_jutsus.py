"""Source fidelity, assisted selection and compatibility with existing creations."""
import hashlib
import random
import re
import unittest
from collections import Counter
from copy import deepcopy
from unittest.mock import patch
from criador import engine as e, encounters, jutsus as j, workshop
from criador.resumos_jutsus import quick_summary
from criador.server import validate_npc


def build(**config):
    return e.generate({'seed':'JIRAYA-REGRESSION', 'config':config})


class JirayaTests(unittest.TestCase):
    def test_source_coverage_and_metadata(self):
        report = e.read('jiraya_validacao')
        self.assertEqual(hashlib.sha256((e.ROOT / 'Jutsus-Jiraya.pdf').read_bytes()).hexdigest(), report['sha256'])
        self.assertEqual(report['classification_headers'], len(j.CATALOG))
        self.assertEqual(len(j.BY_ID), 1413)
        self.assertEqual(Counter(x['classificacao_original'] for x in j.CATALOG),
                         {'Ninjutsu':574,'Genjutsu':269,'Taijutsu':175,'Bukijutsu':395})
        self.assertEqual(report['warnings'], [])
        self.assertEqual(report['duplicate_names'], {})
        for x in j.CATALOG:
            self.assertTrue(1 <= x['pdf_page'] <= x['pdf_end_page'] <= 341)
            self.assertEqual(x['source_id'], 'jiraya')
            for k in ('nome','rank','classificacao_original','tempo_conjuracao','alcance','duracao','componentes','custo','keywords','descricao','texto_original'):
                self.assertTrue(x[k], (x['id'], k))
            self.assertEqual(x['texto_original'].count('Classification:'), 1)

    def test_fireball_original_mechanics(self):
        x = next(x for x in j.CATALOG if x['nome']=='Fire Release: Fireball')
        n = build(); a = e.add_jutsu({'npc':n,'id':x['id']})['action']
        self.assertEqual((a['rank'],a['cost'],a['sourcePage']),('D',5,86))
        self.assertEqual(a['name'], 'Liberação de Fogo: Bola de Fogo')
        self.assertIn('4d6+4 de dano de fogo', a['description'])
        self.assertIn('3', x['upcast_pt'])
        self.assertIn('increase the cost of this jutsu by 3', a['originalDescription'])
        self.assertEqual(a['quickSummary']['label'], '4d6+4 - REF')
        self.assertEqual(a['originalText'],x['texto_original'])
        self.assertIsNone(a['damage'])  # Never guess a roll from conditional/upcast prose.
        self.assertIsNone(a['dc'])

    def test_rank_inside_description_does_not_overwrite_header(self):
        x = next(x for x in j.CATALOG if x['nome']=='Water Release: Heavenly Mirror of Hope')
        self.assertEqual((x['rank'],x['pdf_page']),('B',111))
        self.assertIn('B-',x['texto_original'])

    def test_auto_entries_are_real_and_obey_filters(self):
        for style in j.STYLES:
            for element in e.ELEMENTS:
                for level in (1,8,20):
                    n=build(level=level,element=element,jutsuStyle=style,jutsuCount=12)
                    c,s=n['config'],n['stats']; kit=n['actions'][1:]
                    self.assertEqual(n['actions'][0]['sourceKind'],'basic')
                    self.assertEqual(len({a['id'] for a in kit}),len(kit))
                    for a in kit:
                        x=j.BY_ID[a['id']]
                        self.assertEqual(a['name'],x['nome_pt'])
                        self.assertEqual(a['originalName'],x['nome'])
                        self.assertEqual(a['cost'],x['custo_numerico'])
                        self.assertEqual(j.reasons(x,c,s,e.RANKS[e.highest_rank(c)]),[])

    def test_explicit_requirements_and_empty_pool(self):
        n=build(jutsuStyle='Bukijutsu')
        self.assertEqual(n['jutsuSelection']['selected'],0)
        n=build(jutsuStyle='Bukijutsu',jutsuWeapons=True,jutsuCount=12)
        self.assertEqual(n['jutsuSelection']['selected'],12)
        self.assertTrue(all(a['type']=='Bukijutsu' for a in n['actions'][1:]))
        c=e.normalize({'element':'Fogo'},random.Random(0));s=e.stats(c)
        for keyword,option in [('Medical','jutsuMedical'),('Fuinjutsu','jutsuSealing')]:
            x=next(x for x in j.CATALOG if keyword in x['keywords'] and x['rank']=='D')
            self.assertTrue(any(keyword in r for r in j.reasons(x,c,s,'D')))
            self.assertFalse(any(keyword in r for r in j.reasons(x,dict(c,**{option:True}),s,'D')))

    def test_auto_kit_includes_highest_eligible_rank(self):
        profiles = [('Standard', level, rank) for level, rank in ((1,'D'),(5,'C'),(9,'B'),(13,'A'),(17,'S'))]
        profiles += [('Elite', level, rank) for level, rank in ((3,'C'),(7,'B'),(11,'A'),(15,'S'))]
        profiles += [('Solo', level, rank) for level, rank in ((5,'C'),(7,'B'),(11,'A'),(15,'S'))]
        profiles += [('Minion',10,'D'),('Minion',11,'C')]
        for cls, level, expected in profiles:
            for count in (1,5):
                for seed in ('15','72','RANK-REGRESSION'):
                    with self.subTest(cls=cls,level=level,count=count,seed=seed):
                        n=e.generate({'seed':seed,'config':{'class':cls,'level':level,'rank':'S','jutsuCount':count}})
                        ranks=[a['rank'] for a in n['actions'][1:]]
                        self.assertEqual(n['jutsuSelection']['maxRank'],expected)
                        self.assertIn(expected,ranks)
                        self.assertEqual(len(ranks),1 if cls=='Minion' else count)
        capped=build(level=30,rank='D',jutsuCount=1)
        self.assertEqual(capped['actions'][1]['rank'],'D')

    def test_highest_rank_falls_back_after_requirement_filters(self):
        c=e.normalize({'level':20,'element':'Fogo','jutsuCount':3},random.Random(0));s=e.stats(c)
        catalog=[next(x for x in j.CATALOG if x['rank']==rank and not j.reasons(x,c,s,'S')) for rank in 'DCB']
        # The only B technique needs a weapon; C is the highest eligible rank.
        catalog[-1]=dict(catalog[-1],componentes='W')
        with patch.object(j,'CATALOG',catalog):
            actions,selection=j.select(c,s,random.Random(0),'S')
        self.assertEqual(actions[0]['rank'],'C')
        self.assertEqual({a['rank'] for a in actions},{'D','C'})
        self.assertEqual((selection['available'],selection['requested'],selection['selected']),(2,3,2))

    def test_minion_cost_is_explicit_profile_override(self):
        n=build(**{'class':'Minion'},level=20,jutsuCount=12)
        self.assertEqual(len(n['actions']),2)
        a=n['actions'][1];x=j.BY_ID[a['id']]
        self.assertTrue(a['minionFree']);self.assertEqual(a['cost'],0)
        self.assertEqual(a['baseCost'],x['custo']);self.assertGreater(x['custo_numerico'],0)
        self.assertIn('um jutsu D/C gratuito por turno',a['description'])

    def test_special_cost_is_not_assumed_or_free(self):
        n=build(**{'class':'Minion'})
        x=next(x for x in j.CATALOG if x['custo_numerico'] is None)
        result=e.add_jutsu({'npc':n,'id':x['id']})
        self.assertIsNone(result['action']['cost'])
        self.assertFalse(result['action']['minionFree'])
        self.assertTrue(any('Custo especial' in w for w in result['warnings']))

    def test_book_import_rebuilds_canonical_data(self):
        n=build();a=n['actions'][1];ident=a['catalogId']
        a.update(name='Jutsu inventado',description='Efeito falso',cost=999,sourcePage=1)
        saved=validate_npc(n);a=saved['actions'][1];x=j.BY_ID[ident]
        self.assertEqual((a['name'],a['cost'],a['sourcePage']),(x['nome_pt'],x['custo_numerico'],x['pdf_page']))
        n['actions'][1]['catalogId']='does-not-exist'
        with self.assertRaises(ValueError):validate_npc(n)

    def test_manual_book_additions_and_personalizations_survive(self):
        n=build(jutsuCount=1)
        x=next(x for x in j.CATALOG if x['id'] not in {a['id'] for a in n['actions']})
        n['actions'].append(e.add_jutsu({'npc':n,'id':x['id']})['action'])
        n['config']['level']=14
        n=e.recalculate(n)
        self.assertEqual(sum(a['id']==x['id'] for a in n['actions']),1)
        a=next(a for a in n['actions'] if a['id']==x['id'])
        a.update(sourceKind='custom',review='manual',name='Variação da minha mesa',cost=42)
        updated=validate_npc(e.recalculate(n))
        self.assertEqual(next(a for a in updated['actions'] if a['id']==x['id'])['cost'],42)

    def test_legacy_preservation_and_explicit_upgrade(self):
        n=build(jutsuSource='freeform');n['config'].pop('jutsuSource')
        n.update(name='Meu NPC',secret='Segredo da campanha',notes='Anotações')
        n['actions'].append(dict(id='custom',name='Recurso do mestre',description='Original',review='manual'))
        self.assertEqual(validate_npc(n)['config']['jutsuSource'],'freeform')
        self.assertTrue(any(a['id']=='burst' for a in e.recalculate(n)['actions']))
        n['config']['jutsuSource']='jiraya';updated=e.recalculate(n)
        self.assertFalse(any(a['id']=='burst' for a in updated['actions']))
        self.assertEqual(updated['secret'],n['secret']);self.assertEqual(updated['notes'],n['notes'])
        self.assertEqual(updated['actions'][-1]['id'],'custom')

    def test_encounters_batches_models_propagate_options(self):
        settings=dict(jutsuSource='jiraya',jutsuStyle='Genjutsu',jutsuCount=2,jutsuSealing=True)
        config=dict(party=[{'level':8}]*4,**settings)
        encounter=encounters.generate({'seed':'JIRAYA-ENC','config':config})
        for n in encounter['npcs']:
            for k,v in settings.items():self.assertEqual(n['config'][k],v)
            self.assertTrue(all(a['sourceKind']=='book' for a in n['actions'][1:]))
        added=encounters.revise({'encounter':encounter,'op':'add'})['npcs'][-1]
        self.assertEqual(added['config']['jutsuStyle'],'Genjutsu')
        batch=workshop.batch({'count':3,'config':settings})
        self.assertTrue(all(n['config']['jutsuCount']==2 for n in batch['npcs']))
        model=workshop.validate_model(dict(entity='model',kind='npc',name='Jiraya',config=settings))
        self.assertEqual(model['config'],settings)
        legacy=encounters.generate({'config':dict(config,jutsuSource='freeform')})
        for n in legacy['npcs']:n['config'].pop('jutsuSource')
        changed=encounters.revise({'encounter':legacy,'op':'jutsus'})
        self.assertEqual(changed['objective'],legacy['objective'])
        self.assertEqual(changed['analysis'],legacy['analysis'])
        self.assertTrue(all(n['config']['jutsuSource']=='jiraya' for n in changed['npcs']))

    def test_invalid_jutsu_options(self):
        for c in [dict(jutsuCount=-1),dict(jutsuCount=13),dict(jutsuCount=1.5),dict(jutsuCount='1'),
                  dict(jutsuSource='inventado'),dict(jutsuMedical='false'),dict(jutsuStyle='Outro')]:
            with self.subTest(c=c),self.assertRaises(ValueError):build(**c)

    def test_translation_coverage_source_integrity_and_numbers(self):
        originals=e.read('jutsus_jiraya')
        self.assertEqual(len(j.TRANSLATIONS),1413)
        self.assertEqual(e.read('jiraya_traducao_validacao')['missing'],[])
        # Additional numbers only explain an existing die/operator in these reviewed passages.
        added_notes={'jiraya-1332':Counter({'4':1}), 'jiraya-1382':Counter({'5':1,'10':1})}
        for source in originals:
            x=j.BY_ID[source['id']]
            for key,value in source.items():self.assertEqual(x[key],value,(x['id'],key))
            self.assertEqual(x['source_sha256'],hashlib.sha256(source['texto_original'].encode()).hexdigest())
            self.assertTrue(x['resumo']['label'])
            for field in ['nome','descricao','upcast','tempo_conjuracao','alcance','duracao','custo']:
                translated=x[field+'_pt']
                if source[field]:self.assertTrue(translated,(x['id'],field))
                self.assertNotRegex(translated,r'ZXQ[A-Z]{2}')
            for field in ['descricao','upcast']:
                # "f00t" is a typo for "foot" in the supplied PDF, not a numeric value.
                before=Counter(re.findall(r'\d+',source[field].replace('f00t','foot')))
                after=Counter(re.findall(r'\d+',x[field+'_pt']))
                self.assertEqual(before-after,Counter(),(x['id'],field,'omitted numbers'))
                self.assertEqual(after-before,added_notes.get(x['id'],Counter()) if field=='descricao' else Counter(),(x['id'],field,'added numbers'))
        self.assertIn('metade',j.BY_ID['jiraya-0275']['descricao_pt'])
        self.assertIn('um quarto',j.BY_ID['jiraya-1405']['descricao_pt'])

    def test_reading_summary_keeps_resolution_and_complex_effects_distinct(self):
        def summary(text,upcast='At Higher Ranks: You deal 20d12 damage.'):
            return quick_summary(dict(nome='Regression technique',descricao=text,upcast=upcast))['label']
        self.assertEqual(summary('The target makes a Dexterity saving throw. On a failure it takes 4d6+4 Fire damage.'),'4d6+4 - REF')
        self.assertEqual(summary('Make a ranged Ninjutsu attack. On a hit the target takes 3d10+3 Fire damage.'),'3d10+3 - Ataque')
        self.assertEqual(summary('Make a melee Taijutsu attack. On a hit the target takes 2d12 damage. The target makes a Constitution saving throw or falls prone.'),'2d12 - Ataque + CON')
        self.assertEqual(summary('The target regains 4d6+6 hit points.'),'Cura 4d6+6')
        self.assertEqual(summary('You reduce the triggering damage by 3d6.'),'Redução de dano')
        self.assertEqual(summary('Make a melee Taijutsu attack. On a hit you deal your [weapons damage] + 3d8 damage.'),'Ataque')
        self.assertNotIn('20d12',summary('You can manipulate objects.'))
        self.assertEqual(summary('On a hit the target takes 4d6 + your Ninjutsu ability modifier damage.'),'4d6 + mod. · dano')
        self.assertNotIn('4d6 - REF',summary('The target makes a Dexterity saving throw. Choose one of the following effects. It takes 4d6 fire damage or 3d10 cold damage.'))
        for name,label in [('jiraya-0055','Cura 4d6+6'),('jiraya-1163','Reduz arma + 3d6')]:
            self.assertEqual(j.BY_ID[name]['resumo']['label'],label)

    def test_localization_refreshes_old_book_drafts_without_reset_or_mutation(self):
        n=build();n['combat'].update(hp=2,cp=1);n['notes']='Não perder notas'
        n['actions'].append(dict(id='my-action',sourceKind='custom',name='Meu jutsu',description='Meu efeito',cost=7))
        a=n['actions'][1];x=j.BY_ID[a['catalogId']]
        a.update(name=x['nome'],description=x['descricao'],cost=99)
        for key in ['translationVersion','quickSummary','originalDescription']:a.pop(key,None)
        before=deepcopy(n);updated=j.localize(n)
        self.assertEqual(n,before)
        for key in set(n)-{'actions'}:self.assertEqual(updated[key],n[key],key)
        self.assertEqual(updated['actions'][-1],n['actions'][-1])
        self.assertEqual(updated['actions'][1]['cost'],99)
        self.assertEqual(updated['actions'][1]['name'],x['nome_pt'])
        self.assertEqual(updated['actions'][1]['originalDescription'],x['texto_original'])
        self.assertEqual(j.localize(updated),updated)
        enc=encounters.generate({'seed':'LOCALIZE','config':{'party':[{'level':8}]*4}})
        enc['npcs'][0]=n
        localized=j.localize(enc)
        self.assertEqual(localized['analysis'],enc['analysis'])
        self.assertEqual(localized['npcs'][0],updated)
        for invalid in [[],{},dict(entity='encounter',npcs={}),dict(actions=[None])]:
            with self.assertRaises(ValueError):j.localize(invalid)


if __name__=='__main__':unittest.main(verbosity=2)
