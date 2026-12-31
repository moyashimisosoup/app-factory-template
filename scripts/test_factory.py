import copy
import json
import unittest
from unittest.mock import patch
import factory as f

def body(**kw):
    d=dict(schema_version=1,repo_name='sample-app',app_name='サンプル',description='テスト',visibility='private',decision='adopted')
    d.update(kw)
    return f.MARKER+'\n~~~json\n'+json.dumps(d)+'\n~~~'

def event(owner='alice', **kw):
    e=dict(action='labeled',label={'name':f.LABEL},sender={'login':owner},repository={'full_name':owner+'/my-factory','private':True,'default_branch':'main','owner':{'login':owner,'type':'User'}},issue={'number':7,'id':700,'title':'Sample','state':'open','user':{'login':owner},'body':body(),'labels':[{'name':f.LABEL}]})
    e.update(kw)
    return e

class Tests(unittest.TestCase):
    def test_private(self): self.assertEqual(f.parse(body())['visibility'],'private')
    def test_public(self): self.assertEqual(f.parse(body(visibility='public',public_repo_ack=True))['visibility'],'public')
    def test_bad_requests(self):
        for kw in [dict(visibility='public'),dict(visibility='public',public_repo_ack=1),dict(repo_name='../bad'),dict(repo_name='replace-this-slug'),dict(decision='idea'),dict(target_owner='bob'),dict(schema_version=True),dict(description='a\nb')]:
            with self.subTest(kw=kw),self.assertRaises(f.FactoryError): f.parse(body(**kw))
    def test_duplicate(self):
        with self.assertRaises(f.FactoryError): f.parse(body().replace('"private"','"public", "visibility":"private"'))
    def test_multiple(self):
        with self.assertRaises(f.FactoryError): f.parse(body()+body())
    def test_two_owners(self):
        for owner in ['alice','bob']: self.assertEqual(f.validate_factory(event(owner)['repository'],owner+'/my-factory',owner),owner)
    def test_other_actor(self):
        with self.assertRaises(f.FactoryError): f.validate_factory(event()['repository'],'alice/my-factory','bob')
    def test_wrong_author(self):
        e=event();e['issue']['user']['login']='bob'
        with self.assertRaises(f.FactoryError): f.validate_issue(e['issue'],'alice',7)
    def test_wrong_sender(self):
        with self.assertRaises(f.FactoryError): f.dispatch(event(sender={'login':'bob'}),'alice/my-factory','alice','issue')
    def test_public_factory(self):
        e=event();e['repository']['private']=False
        with self.assertRaises(f.FactoryError): f.validate_factory(e['repository'],'alice/my-factory','alice')
    def test_org_factory(self):
        e=event();e['repository']['owner']['type']='Organization'
        with self.assertRaises(f.FactoryError): f.validate_factory(e['repository'],'alice/my-factory','alice')
    def test_no_label(self):
        with self.assertRaises(f.FactoryError): f.validate_issue(dict(event()['issue'],labels=[]),'alice',7)
    def test_missing_token(self):
        with patch.object(f,'api') as a:
            with self.assertRaises(f.FactoryError): self.invoke(event(),creator='')
            a.assert_not_called()
    def invoke(self,e,creator='creator',allow_public=False):
        return f.create_from_snapshot(e['repository']['full_name'],e['repository']['owner']['login'],7,e['issue'],'issue',creator,allow_public=allow_public)
    def test_wrong_token(self):
        e=event()
        with patch.object(f,'api',side_effect=[(200,e['issue']),(200,{'login':'bob'})]) as a:
            with self.assertRaisesRegex(f.FactoryError,'another account'): self.invoke(e)
            self.assertEqual(a.call_count,2)
    def test_edited_issue(self):
        e=event(); live=copy.deepcopy(e['issue']);live['body']=body(repo_name='other-app')
        with patch.object(f,'api',return_value=(200,live)) as a:
            with self.assertRaisesRegex(f.FactoryError,'changed'): self.invoke(e)
            self.assertEqual(a.call_count,1)
    def test_prior_attempt(self):
        e=event()
        with patch.object(f,'api',side_effect=[(200,e['issue']),(200,{'login':'alice'}),(200,[{'user':{'login':'github-actions[bot]'},'body':f.LOCK+'old -->'}])]) as a:
            with self.assertRaisesRegex(f.FactoryError,'Prior approval'): self.invoke(e)
            self.assertEqual(a.call_count,3)
    def test_collision(self):
        e=event()
        with patch.object(f,'api',side_effect=[(200,e['issue']),(200,{'login':'alice'}),(200,[]),(200,{})]) as a:
            with self.assertRaisesRegex(f.FactoryError,'already exists'): self.invoke(e)
            self.assertEqual(a.call_count,4)
    def simulate(self,public=False,fail_at=None,initial=0):
        e=event('bob');e['issue']['body']=body(visibility='public',public_repo_ack=True) if public else body()
        obj={'id':123,'full_name':'bob/sample-app','private':not public}; comments=[{'user':{'login':'bob'},'body':'memo'}]*initial; posts=[]; count=0
        def api(token,method,path,payload=None):
            nonlocal count
            count+=1
            if path.endswith('/comments?per_page=100'): return 200, ([] if fail_at=='lock' else comments.copy())
            if path.endswith('/comments'):
                comments.append({'user':{'login':'github-actions[bot]'},'body':payload['body']});return 201,{}
            if path.endswith('/issues/7'):
                live=copy.deepcopy(e['issue'])
                if comments and fail_at=='withdraw': live['labels']=[]
                return 200,live
            if path=='/repos/bob/my-factory': return 200,dict(e['repository'],private=fail_at!='factory-public')
            if path=='/user': return 200,{'login':'bob'}
            if path=='/user/repos': posts.append(payload);return 201,obj
            if path=='/repos/bob/sample-app': return (200,dict(obj,private=public) if fail_at=='readback' else obj) if posts else (404,None)
            raise AssertionError(path)
        with patch.object(f,'api',side_effect=api):
            if fail_at:
                with self.assertRaises(f.FactoryError): self.invoke(e,allow_public=public)
            else: self.assertEqual(self.invoke(e,allow_public=public),'public' if public else 'private')
        if initial >= 98:
            self.assertEqual(len(comments), initial)
        self.assertEqual(len(posts),0 if fail_at in ('lock','withdraw','factory-public','capacity') else 1)
        if posts: self.assertIs(posts[0]['private'],not public)
        if not fail_at: self.assertIn(f.RESULT,comments[-1]['body'])
    def test_comment_capacity(self):
        for n in (97,98,99,100):
            with self.subTest(count=n):
                self.simulate(initial=n,fail_at='capacity' if n>=98 else None)

    def test_public_disabled_before_api(self):
        e=event();e['issue']['body']=body(visibility='public',public_repo_ack=True)
        with patch.object(f,'api') as a:
            with self.assertRaisesRegex(f.FactoryError,'Public creation is disabled'): self.invoke(e)
            a.assert_not_called()
    def test_result_record_also_blocks_replay(self):
        e=event()
        with patch.object(f,'api',side_effect=[(200,e['issue']),(200,{'login':'alice'}),(200,[{'user':{'login':'github-actions[bot]'},'body':f.RESULT+'old -->'}])]) as a:
            with self.assertRaisesRegex(f.FactoryError,'Prior approval'): self.invoke(e)
            self.assertEqual(a.call_count,3)
    def test_rerun_never_calls_worker(self):
        with patch.dict(f.os.environ,{'FACTORY_ENABLED':'true','GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_REF':'refs/heads/main','GITHUB_RUN_ATTEMPT':'2'},clear=True),patch.object(f,'dispatch') as worker:
            self.assertEqual(f.main(),2)
            worker.assert_not_called()
    def test_trigger_actor_mismatch(self):
        env={'FACTORY_ENABLED':'true','GITHUB_EVENT_NAME':'workflow_dispatch','GITHUB_REF':'refs/heads/main','GITHUB_RUN_ATTEMPT':'1','GITHUB_TRIGGERING_ACTOR':'bob','GITHUB_REPOSITORY_OWNER':'alice'}
        with patch.dict(f.os.environ,env,clear=True),patch.object(f,'dispatch') as worker:
            self.assertEqual(f.main(),2)
            worker.assert_not_called()
    def test_no_redirect(self):
        self.assertIsNone(f.NoRedirect().redirect_request(None,None,302,'redirect',{},'https://example.com'))
    def test_create_private(self): self.simulate()
    def test_create_public(self): self.simulate(True)
    def test_lock_readback(self): self.simulate(fail_at='lock')
    def test_withdrawn_label(self): self.simulate(fail_at='withdraw')
    def test_factory_changed_to_public(self): self.simulate(fail_at='factory-public')
    def test_bad_readback(self): self.simulate(fail_at='readback')

if __name__=='__main__': unittest.main()
