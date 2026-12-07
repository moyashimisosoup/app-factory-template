"""Read-only setup diagnostics. Never calls POST /user/repos."""
import argparse
import os
import sys
from factory import api, require, FactoryError

def check(repo, owner, actor, issue_token, creator_token=None, *, check_creator=False):
    require(owner == actor and repo.split('/')[0] == owner, 'Only the personal factory owner can run diagnostics.')
    status, meta = api(issue_token,'GET','/repos/'+repo)
    require(status==200 and isinstance(meta,dict) and meta.get('full_name')==repo and meta.get('private') is True and meta.get('owner',{}).get('login')==owner and meta.get('owner',{}).get('type')=='User', 'Private personal factory required.')
    require(meta.get('default_branch')=='main','Default branch must be main.')
    require(meta.get('has_issues') is True,'Enable Issues in Settings.')
    status, label = api(issue_token,'GET','/repos/'+repo+'/labels/factory-approved')
    require(status==200 and isinstance(label,dict) and label.get('name')=='factory-approved','Create factory-approved label in Issues > Labels.')
    if check_creator:
        require(bool(creator_token),'Creator secret is missing.')
        status, me=api(creator_token,'GET','/user')
        require(status==200 and isinstance(me,dict) and me.get('login','').lower()==owner.lower(),'Creator token identity could not be verified.')
    return 'identity verified; creation permission not exercised' if check_creator else 'configuration verified; credential not checked'

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--check-creator',action='store_true')
    args=p.parse_args()
    try:
        require(os.environ.get('GITHUB_EVENT_NAME')=='workflow_dispatch','Manual dispatch required.')
        require(os.environ.get('GITHUB_REF')=='refs/heads/main','Run from main only.')
        require(os.environ.get('GITHUB_RUN_ATTEMPT')=='1','Start a new diagnostic rather than rerun.')
        require(os.environ.get('GITHUB_TRIGGERING_ACTOR')==os.environ.get('GITHUB_REPOSITORY_OWNER'),'Owner dispatch required.')
        print(check(os.environ['GITHUB_REPOSITORY'],os.environ['GITHUB_REPOSITORY_OWNER'],os.environ['GITHUB_ACTOR'],os.environ.get('APP_FACTORY_ISSUE_TOKEN',''),os.environ.get('APP_FACTORY_REPO_CREATOR',''),check_creator=args.check_creator))
        return 0
    except FactoryError as e:
        print('Setup: '+str(e),file=sys.stderr)
        return 2
    except Exception:
        print('Setup: unexpected failure; inspect settings without exposing tokens.',file=sys.stderr)
        return 2

if __name__=='__main__': sys.exit(main())
