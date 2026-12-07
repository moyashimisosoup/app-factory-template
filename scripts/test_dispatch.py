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
