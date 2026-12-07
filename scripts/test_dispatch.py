import copy
import json
import os
import unittest
from pathlib import Path
from unittest.mock import patch
import factory as f
from test_factory import event, body

def fixture(mode='prepare'):
    e=event()
    e['inputs']={'mode':mode,'issue_number':'7','repo_name':'sample-app','visibility':'private','digest':f.approval_digest('alice/my-factory',7,e['issue']),'confirm_create':'true'}
    return e

class DispatchTests(unittest.TestCase):
    def invoke(self,e,**kw):
        return f.dispatch(e,'alice/my-factory','alice','issue',**kw)
    def test_prepare_get_only(self):
        e=fixture()
        with patch.object(f,'api',side_effect=[(200,e['repository']),(200,e['issue'])]) as api, patch.object(f,'create_from_snapshot') as create:
            result=self.invoke(e)
            self.assertEqual(result['digest'],e['inputs']['digest'])
            self.assertEqual([x.args[1] for x in api.call_args_list],['GET','GET'])
            create.assert_not_called()
    def test_create_disabled_or_no_isolation(self):
        for enabled,isolated in [(False,False),(True,False),(False,True)]:
            with patch.object(f,'api') as api:
                with self.assertRaisesRegex(f.FactoryError,'disabled or'):
                    self.invoke(fixture('create'),enabled=enabled,isolated=isolated)
                api.assert_not_called()
    def test_explicit_confirmation_required(self):
        e=fixture('create');e['inputs']['confirm_create']='false'
        with patch.object(f,'api') as api:
            with self.assertRaisesRegex(f.FactoryError,'confirmation'):
                self.invoke(e,enabled=True,isolated=True)
            api.assert_not_called()
    def test_create_matching_snapshot(self):
        e=fixture('create')
        with patch.object(f,'api',side_effect=[(200,e['repository']),(200,e['issue'])]),patch.object(f,'create_from_snapshot',return_value='private') as create:
            self.assertEqual(self.invoke(e,enabled=True,isolated=True,creator_token='creator'),{'mode':'create','visibility':'private'})
            create.assert_called_once_with('alice/my-factory','alice',7,e['issue'],'issue','creator',allow_public=False)
    def test_mutation_rejected(self):
        for field,value in [('title','edited title'),('body',body(description='edited')),('id',701)]:
            e=fixture('create');live=copy.deepcopy(e['issue']);live[field]=value
            with patch.object(f,'api',side_effect=[(200,e['repository']),(200,live)]),patch.object(f,'create_from_snapshot') as create:
                with self.assertRaisesRegex(f.FactoryError,'do not match'):
                    self.invoke(e,enabled=True,isolated=True)
                create.assert_not_called()
    def test_wrong_slug_or_visibility_or_digest(self):
        for k,v in [('repo_name','other-app'),('visibility','public'),('digest','0'*64)]:
            e=fixture('create');e['inputs'][k]=v
            with patch.object(f,'api',side_effect=[(200,e['repository']),(200,e['issue'])]),patch.object(f,'create_from_snapshot') as create:
                with self.assertRaisesRegex(f.FactoryError,'do not match'):
                    self.invoke(e,enabled=True,isolated=True)
                create.assert_not_called()
    def test_malformed_issue_number_before_api(self):
        for value in ['0','-1','7/../8','1e2','',7,'99999999999']:
            e=fixture();e['inputs']['issue_number']=value
            with patch.object(f,'api') as api:
                with self.assertRaisesRegex(f.FactoryError,'issue number'): self.invoke(e)
                api.assert_not_called()
    def test_live_factory_public(self):
        e=fixture()
        with patch.object(f,'api',return_value=(200,dict(e['repository'],private=False))) as api:
            with self.assertRaises(f.FactoryError): self.invoke(e)
            self.assertEqual(api.call_count,1)
    def test_label_removed_and_wrong_author(self):
        for live in [dict(fixture()['issue'],labels=[]),dict(fixture()['issue'],user={'login':'bob'})]:
            e=fixture()
            with patch.object(f,'api',side_effect=[(200,e['repository']),(200,live)]),patch.object(f,'create_from_snapshot') as create:
                with self.assertRaises(f.FactoryError): self.invoke(e)
                create.assert_not_called()
    def test_public_requires_separate_gate(self):
        e=fixture();e['issue']['body']=body(visibility='public',public_repo_ack=True)
        with patch.object(f,'api',side_effect=[(200,e['repository']),(200,e['issue'])]):
            with self.assertRaisesRegex(f.FactoryError,'Public creation is disabled'): self.invoke(e)
    def test_legacy_events_and_nonmain_rejected(self):
        for event_name,ref in [('issues','refs/heads/main'),('workflow_dispatch','refs/heads/other')]:
            env={'GITHUB_EVENT_NAME':event_name,'GITHUB_REF':ref,'GITHUB_RUN_ATTEMPT':'1','GITHUB_TRIGGERING_ACTOR':'alice','GITHUB_REPOSITORY_OWNER':'alice'}
            with patch.dict(os.environ,env,clear=True),patch.object(f,'dispatch') as run:
                self.assertEqual(f.main(),2)
                run.assert_not_called()
    def test_workflow_has_no_legacy_trigger_and_prepare_no_secret(self):
        workflow=(Path(__file__).resolve().parent.parent/'.github/workflows/create-repo.yml').read_text()
        self.assertIn('workflow_dispatch:',workflow)
        self.assertNotIn('types: [labeled]',workflow)
        prepare,create=workflow.split('\n  create:\n',1)
        self.assertNotIn('secrets.APP_FACTORY_REPO_CREATOR',prepare)
        self.assertIn('FACTORY_CONTROL_ISOLATED',create)
        self.assertIn('secrets.APP_FACTORY_REPO_CREATOR',create)

    def test_prepare_then_create_end_to_end_mock(self):
        e=fixture()
        comments=[]; created=[]; calls=[]
        dest={'id':990,'full_name':'alice/sample-app','private':True}
        def api(token,method,path,payload=None):
            calls.append((token,method,path))
            if path=='/repos/alice/my-factory':
                return 200,e['repository']
            if path=='/repos/alice/my-factory/issues/7':
                return 200,copy.deepcopy(e['issue'])
            if path.endswith('/comments?per_page=100'):
                return 200,comments.copy()
            if path.endswith('/comments'):
                comments.append({'user':{'login':'github-actions[bot]'},'body':payload['body']})
                return 201,{}
            if path=='/user':
                return 200,{'login':'alice'}
            if path=='/repos/alice/sample-app':
                return (200,dest) if created else (404,None)
            if path=='/user/repos':
                self.assertEqual(token,'creator')
                created.append(payload)
                return 201,dest
            raise AssertionError(path)
        with patch.object(f,'api',side_effect=api):
            result=self.invoke(e)
            self.assertFalse(created)
            self.assertEqual([c[1] for c in calls],['GET','GET'])
            e['inputs'].update(mode='create',digest=result['digest'])
            self.assertEqual(self.invoke(e,enabled=True,isolated=True,creator_token='creator')['visibility'],'private')
            self.assertEqual(len(created),1)
            self.assertIn(f.RESULT,comments[-1]['body'])
            with self.assertRaisesRegex(f.FactoryError,'Prior approval'):
                self.invoke(e,enabled=True,isolated=True,creator_token='creator')
            self.assertEqual(len(created),1)

    def test_result_comment_readback_failure(self):
        e=fixture('create')
        # Successful repository creation and result POST are not sufficient if
        # the final result comment cannot be confirmed. No automatic retry.
        dest={'id':123,'full_name':'alice/sample-app','private':True}
        lock=f.LOCK+e['inputs']['digest']+' -->'
        comments=[{'user':{'login':'github-actions[bot]'},'body':lock}]
        replies=[(200,e['repository']),(200,e['issue']),(200,e['issue']),(200,{'login':'alice'}),(200,[]),(404,None),(201,{}),(200,comments),(200,e['issue']),(200,e['repository']),(200,e['issue']),(201,dest),(200,dest),(201,{}),(200,comments)]
        with patch.object(f,'api',side_effect=replies) as api:
            with self.assertRaisesRegex(f.FactoryError,'result readback failed'):
                self.invoke(e,enabled=True,isolated=True,creator_token='creator')
            self.assertEqual(sum(x.args[1:3]==('POST','/user/repos') for x in api.call_args_list),1)
