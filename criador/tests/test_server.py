"""Contratos HTTP e isolamento local, com banco temporário."""
import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from criador.server import Handler, Store


class HTTPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory()
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        cls.server.store=Store(cls.tmp.name)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.url=f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join();cls.tmp.cleanup()

    def request(self,path,data=None,headers=None,method=None):
        req=Request(self.url+path,data=json.dumps(data).encode() if data is not None else None,
                    headers=headers or {},method=method)
        try:
            with urlopen(req,timeout=5) as res:return res.status,res.read(),res.headers
        except HTTPError as exc:return exc.code,exc.read(),exc.headers

    def test_local_api_workflow(self):
        status,body,_=self.request('/api/generate',{'seed':'API','config':{'level':8}})
        self.assertEqual(status,200)
        n=json.loads(body)
        status,body,_=self.request('/api/npcs',n)
        self.assertEqual(status,201)
        saved=json.loads(body)
        self.assertEqual(self.request('/api/npcs/'+saved['id'])[0],200)
        self.assertEqual(self.request('/api/npcs/'+saved['id'],method='DELETE')[0],200)
        self.assertEqual(self.request('/api/npcs/'+saved['id'])[0],404)

    def test_origin_and_host_validation(self):
        self.assertEqual(self.request('/api/generate',{},headers={'Origin':'https://example.com'})[0],403)
        self.assertEqual(self.request('/api/npcs',headers={'Host':'attacker.example'})[0],403)
        self.assertEqual(self.request('/api/health',headers={'Origin':self.url})[0],200)

    def test_jiraya_source_catalogue_and_action(self):
        status,body,headers=self.request('/source/jiraya')
        self.assertEqual(status,200)
        self.assertTrue(body.startswith(b'%PDF'))
        self.assertIn('application/pdf',headers['Content-Type'])
        status,body,_=self.request('/api/catalog?kind=jutsu&q=Fireball')
        self.assertEqual(status,200)
        x=next(x for x in json.loads(body)['items'] if x['nome']=='Fire Release: Fireball')
        _,body,_=self.request('/api/generate',{'config':{'element':'Fogo'}})
        status,body,_=self.request('/api/jutsu/action',{'npc':json.loads(body),'id':x['id']})
        self.assertEqual(status,200)
        self.assertEqual(json.loads(body)['action']['sourcePage'],86)
        self.assertEqual(self.request('/docs/jutsus')[0],200)
        self.assertEqual(self.request('/api/jutsu/action',{'npc':{},'id':'not-a-jutsu'})[0],400)

    def test_filesystem_isolation(self):
        for path in ['/../README.md','/%2e%2e/README.md','/criador/server.py','/dados/bingo.sqlite3','/source/missing','/docs/missing']:
            self.assertEqual(self.request(path)[0],404,path)
        self.assertEqual(self.request('/docs/perfil')[0],200)
        self.assertEqual(self.request('/app.js')[0],200)

    def test_localize_existing_jutsus_without_changing_combat(self):
        _,body,_=self.request('/api/generate',{'config':{'element':'Fogo'}})
        n=json.loads(body);n['combat'].update(hp=1,cp=2)
        a=n['actions'][1];a['name']=a['originalName'];a.pop('translationVersion')
        status,body,_=self.request('/api/localize',n)
        self.assertEqual(status,200)
        localized=json.loads(body)
        self.assertEqual(localized['combat'],n['combat'])
        self.assertEqual(localized['seed'],n['seed'])
        self.assertEqual(localized['actions'][1]['translationVersion'],'pt-1')
        self.assertTrue(localized['actions'][1]['quickSummary']['label'])
        for invalid in [[],{},dict(entity='encounter',npcs=[None])]:
            self.assertEqual(self.request('/api/localize',invalid)[0],400)
        status,body,_=self.request('/api/catalog?kind=jutsu&q=Bola%20de%20Fogo')
        self.assertEqual(status,200)
        self.assertTrue(any(x['id']=='jiraya-0360' for x in json.loads(body)['items']))

    def test_validation_errors_and_headers(self):
        for path,payload in [('/api/generate',{'config':{'level':-1}}),('/api/recalculate',[]),('/api/roll',{'expression':'__import__(1)'}),('/api/import',{'npcs':[]})]:
            status,body,_=self.request(path,payload)
            self.assertEqual(status,400,path)
            self.assertIn('error',json.loads(body))
        status,_,headers=self.request('/')
        self.assertEqual(status,200)
        self.assertIn("script-src 'self'",headers['Content-Security-Policy'])
        self.assertEqual(headers['X-Content-Type-Options'],'nosniff')

    def test_sessions_link_npcs_and_survive_import(self):
        npc=json.loads(self.request('/api/generate',{'seed':'SESSAO-A','config':{'level':3}})[1])
        saved=json.loads(self.request('/api/npcs',npc)[1])
        session={'entity':'session','schemaVersion':1,'name':'Vistoria','number':4,
                 'entries':[{'npcId':saved['id'],'use':'vai','note':'Cena 4'},{'seed':'SEM-FICHA','use':'pode'}]}
        status,body,_=self.request('/api/sessions',session)
        self.assertEqual(status,201)
        stored=json.loads(body)
        self.assertEqual(stored['status'],'planejada')
        self.assertEqual(stored['entries'][0]['seed'],'SESSAO-A')
        self.assertIsNone(stored['entries'][1]['npcId'])
        self.assertIn(stored['id'],[s['id'] for s in json.loads(self.request('/api/sessions')[1])['sessions']])
        self.assertTrue(json.loads(self.request('/api/backup')[1])['sessions'])
        # An exported bundle relinks the session to the new copies created by the import.
        status,body,_=self.request('/api/import',{'npcs':[saved],'sessions':[dict(stored,id=None)]})
        self.assertEqual(status,201)
        self.assertEqual(json.loads(body)['sessions'],1)
        copies=[n for n in json.loads(self.request('/api/npcs')[1])['npcs'] if n['seed']=='SESSAO-A']
        newest=max(copies,key=lambda n:n['updatedAt'])
        imported=[s for s in json.loads(self.request('/api/sessions')[1])['sessions'] if s['id']!=stored['id']]
        self.assertEqual(imported[0]['entries'][0]['npcId'],newest['id'])
        # A session file that references sheets by seed links to what is already saved.
        status,body,_=self.request('/api/import',{'entity':'session','schemaVersion':1,'name':'Por semente','entries':[{'seed':'SESSAO-A','use':'pode'}]})
        self.assertEqual(status,201)
        for bad in ({**session,'entries':[{'npcId':saved['id'],'use':'talvez'}]},{**session,'name':''},{**session,'number':True},{**session,'entries':[{'use':'vai'}]}):
            self.assertEqual(self.request('/api/sessions',bad)[0],400)
        self.assertEqual(self.request('/api/sessions/'+stored['id'],method='DELETE')[0],200)
        self.assertEqual(self.request('/api/sessions/'+stored['id'],method='DELETE')[0],404)


if __name__=='__main__':unittest.main(verbosity=2)
