import unittest
from unittest.mock import patch
import setup_check as s
from factory import FactoryError

META=dict(full_name='alice/factory',private=True,owner={'type':'User','login':'alice'},default_branch='main',has_issues=True)
LABEL={'name':'factory-approved'}

class SetupTests(unittest.TestCase):
    def invoke(self,**kw):
        return s.check('alice/factory','alice',kw.pop('actor','alice'),'issue',**kw)
    def test_configuration_without_creator(self):
        with patch.object(s,'api',side_effect=[(200,META),(200,LABEL)]) as a:
            self.assertIn('not checked',self.invoke())
            self.assertEqual([c.args[1] for c in a.call_args_list],['GET','GET'])
    def test_identity_readonly(self):
        with patch.object(s,'api',side_effect=[(200,META),(200,LABEL),(200,{'login':'alice'})]) as a:
            self.assertIn('not exercised',self.invoke(creator_token='creator',check_creator=True))
            self.assertEqual([c.args[1] for c in a.call_args_list],['GET','GET','GET'])
    def test_wrong_actor(self):
        with patch.object(s,'api') as a:
            with self.assertRaises(FactoryError): self.invoke(actor='bob')
            a.assert_not_called()
    def test_public_factory(self):
        with patch.object(s,'api',return_value=(200,dict(META,private=False))) as a:
            with self.assertRaises(FactoryError): self.invoke()
            self.assertEqual(a.call_count,1)
    def test_missing_label(self):
        with patch.object(s,'api',side_effect=[(200,META),(404,None)]):
            with self.assertRaisesRegex(FactoryError,'label'): self.invoke()
    def test_no_secret(self):
        with patch.object(s,'api',side_effect=[(200,META),(200,LABEL)]) as a:
            with self.assertRaisesRegex(FactoryError,'secret'): self.invoke(check_creator=True)
            self.assertEqual(a.call_count,2)
    def test_wrong_identity(self):
        with patch.object(s,'api',side_effect=[(200,META),(200,LABEL),(200,{'login':'bob'})]):
            with self.assertRaisesRegex(FactoryError,'identity'): self.invoke(creator_token='creator',check_creator=True)
    def test_wrong_branch_or_disabled_issues(self):
        for meta in [dict(META,default_branch='dev'),dict(META,has_issues=False)]:
            with patch.object(s,'api',return_value=(200,meta)) as a:
                with self.assertRaises(FactoryError): self.invoke()
                self.assertEqual(a.call_count,1)
